// THE SFZ OSCILLATOR (0.71.0): sampled instruments read from SFZ files, measured on instruments the tests write
// themselves (sine "samples" at known pitches), so every check is against a number.
#include <catch2/catch_test_macros.hpp>
#include <catch2/matchers/catch_matchers_floating_point.hpp>

#include <juce_audio_formats/juce_audio_formats.h>

#include "dsp/synth/Engine.h"
#include "dsp/synth/Sfz.h"
#include "dsp/synth/SfzStreamer.h"

#include "SynthTestUtils.h"

namespace
{
    // A folder of its own for each test, removed afterwards.
    struct Folder
    {
        Folder() : dir (juce::File::getSpecialLocation (juce::File::tempDirectory)
                            .getChildFile ("pr7k-sfz-" + juce::String (juce::Random::getSystemRandom().nextInt64())))
        {
            dir.createDirectory();
        }
        ~Folder() { dir.deleteRecursively(); }
        juce::File dir;
    };

    // A sine of `hz` for `seconds` at `amplitude` (32-bit float WAV: what's read is what was written), mono or stereo
    // (the right side at half the level, so the sides can be told apart).
    std::vector<float> writeSine (const juce::File& file, double hz, double seconds, float amplitude = 0.5f,
                                  double rate = 48000.0, int channels = 1)
    {
        const auto frames = (int) (seconds * rate);
        juce::AudioBuffer<float> buffer (channels, frames);
        std::vector<float> left ((size_t) frames);
        for (int i = 0; i < frames; ++i)
        {
            const auto v = amplitude * (float) std::sin (juce::MathConstants<double>::twoPi * hz * i / rate);
            left[(size_t) i] = v;
            buffer.setSample (0, i, v);
            if (channels > 1)
                buffer.setSample (1, i, 0.5f * v);
        }
        file.deleteFile();
        file.getParentDirectory().createDirectory();
        juce::WavAudioFormat wav;
        std::unique_ptr<juce::OutputStream> stream (file.createOutputStream().release());
        auto options = juce::AudioFormatWriterOptions().withSampleRate (rate).withNumChannels (channels).withBitsPerSample (32)
                           .withSampleFormat (juce::AudioFormatWriterOptions::SampleFormat::floatingPoint);
        auto writer = wav.createWriterFor (stream, options);
        REQUIRE (writer != nullptr);
        writer->writeFromAudioSampleBuffer (buffer, 0, frames);
        return left;
    }

    juce::File writeSfz (const juce::File& dir, const juce::String& text, const juce::String& name = "test.sfz")
    {
        const auto file = dir.getChildFile (name);
        file.replaceWithText (text);
        return file;
    }

    double hzOf (int note) { return 440.0 * std::exp2 ((note - 69) / 12.0); }

    // The frequency in [from, to) by its zero crossings (placed between samples).
    double frequency (const std::vector<float>& x, size_t from, size_t to)
    {
        double first = -1.0, last = -1.0;
        int crossings = 0;
        for (auto i = from + 1; i < to; ++i)
            if (x[i - 1] < 0.0f && x[i] >= 0.0f)
            {
                const auto at = (double) (i - 1) + (double) (-x[i - 1]) / (double) (x[i] - x[i - 1]);
                if (first < 0.0)
                    first = at;
                else
                    ++crossings;
                last = at;
            }
        return crossings > 0 ? sampleRate * crossings / (last - first) : 0.0;
    }

    // The engine set up to play an SFZ instrument plainly: no filter, no AMP velocity, sustain held, a fast attack;
    // streaming from disk as a bounce does (its own streamer unless given one), or with `heads` only its heads.
    struct SfzPlayer : Player
    {
        enum Disk { stream, heads };
        std::unique_ptr<synth::sfz::Streamer> ownStreamer;
        explicit SfzPlayer (const synth::sfz::Instrument* instrument, Disk disk) : SfzPlayer (instrument, nullptr, true, disk) {}
        explicit SfzPlayer (const synth::sfz::Instrument* instrument, synth::sfz::Streamer* streamer = nullptr, bool wait = true,
                            Disk disk = stream)
        {
            if (streamer == nullptr && disk == stream)
            {
                ownStreamer = std::make_unique<synth::sfz::Streamer>();
                streamer = ownStreamer.get();
            }
            osc().on = true;
            osc().wave = synth::OscWave::sfz;
            osc().instrument = instrument;
            osc().toFilter = false;
            settings.amp.velocity = 0.0f;
            settings.amp.envelope.attackMs = 0.0f;
            settings.amp.envelope.sustain = 1.0f;
            settings.amp.envelope.releaseMs = 50.0f;
            engine.setStreamer (streamer, wait);
        }
    };
}

//==============================================================================
TEST_CASE ("SFZ: the reader takes headers, inheritance, #define, #include and note names", "[sfz]")
{
    Folder f;
    writeSine (f.dir.getChildFile ("samples/c4.wav"), hzOf (60), 0.1);
    writeSine (f.dir.getChildFile ("samples/a4.wav"), hzOf (69), 0.1);
    f.dir.getChildFile ("more.sfz").replaceWithText ("<region> sample=a4.wav lokey=f#4 hikey=b4 pitch_keycenter=a4 lovel=64\n");
    const auto file = writeSfz (f.dir, R"(
        // a comment
        #define $LOUD 6
        <control> default_path=samples/
        <global> amp_veltrack=50
        <group> volume=$LOUD /* inside */ pan=-100
        <region> sample=c4.wav lokey=c4 hikey=f4 pitch_keycenter=60 tune=25 transpose=-1
        #include "more.sfz"
        <region> sample=missing.wav key=30
    )");
    const auto inst = synth::sfz::load (file);
    REQUIRE (inst != nullptr);
    REQUIRE (inst->regions.size() == 2);
    const auto& a = inst->regions[0];
    CHECK (a.loKey == 60);
    CHECK (a.hiKey == 65);
    CHECK_THAT (a.keyCenter, WithinAbs (60.0, 1e-6));
    CHECK_THAT (a.tuneSemitones, WithinAbs (-0.75, 1e-6));
    CHECK_THAT (a.gain, WithinAbs (juce::Decibels::decibelsToGain (6.0f), 1e-5));
    CHECK_THAT (a.pan, WithinAbs (-1.0, 1e-6));
    CHECK_THAT (a.velTrack, WithinAbs (0.5, 1e-6));
    const auto& b = inst->regions[1];
    CHECK (b.loKey == 66);
    CHECK (b.hiKey == 71);
    CHECK_THAT (b.keyCenter, WithinAbs (69.0, 1e-6));
    CHECK (b.loVel == 64);
    CHECK_THAT (b.gain, WithinAbs (juce::Decibels::decibelsToGain (6.0f), 1e-5));   // the <group> carries into the #include
    CHECK (inst->problems.joinIntoString (";").contains ("missing.wav"));
    CHECK (inst->loKey == 60);
    CHECK (inst->hiKey == 71);
    CHECK (! inst->streamed);   // 0.1 s: all of it in the head
}

TEST_CASE ("SFZ: #include names take the #defines, redefined between them (0.76.0)", "[sfz]")
{
    // As SSO's grand piano: "#define $DYN PP" then "#include "$DIR/$DYN.txt"", again for each layer. Before 0.76.0 the
    // include's name kept "$DIR/$DYN.txt" and nothing was read.
    Folder f;
    writeSine (f.dir.getChildFile ("samples/soft.wav"), hzOf (60), 0.1);
    writeSine (f.dir.getChildFile ("samples/loud.wav"), hzOf (60), 0.1);
    f.dir.getChildFile ("Data/PP.txt").create();
    f.dir.getChildFile ("Data/PP.txt").replaceWithText ("<region> sample=soft.$EXT key=60\n");
    f.dir.getChildFile ("Data/FF.txt").replaceWithText ("<region> sample=loud.$EXT key=60\n");
    const auto file = writeSfz (f.dir, R"(
        #define $DIR Data
        #define $EXT wav
        <control> default_path=samples/
        <group> lovel=1 hivel=64
        #define $DYN PP
        #include "$DIR/$DYN.txt"
        <group> lovel=65 hivel=127
        #define $DYN FF
        #include "$DIR/$DYN.txt"
    )");
    const auto inst = synth::sfz::load (file);
    REQUIRE (inst != nullptr);
    REQUIRE (inst->regions.size() == 2);
    CHECK (inst->samples.size() == 2);
    CHECK (inst->regions[0].hiVel == 64);
    CHECK (inst->regions[1].loVel == 65);
    CHECK (inst->samples[(size_t) inst->regions[0].sample]->file.getFileName() == "soft.wav");
    CHECK (inst->samples[(size_t) inst->regions[1].sample]->file.getFileName() == "loud.wav");
}

TEST_CASE ("SFZ: each key plays its region at the right pitch, with TUNE, PITCH_KEYTRACK and the oscillator's own pitch", "[sfz]")
{
    Folder f;
    writeSine (f.dir.getChildFile ("c4.wav"), hzOf (60), 1.0);
    writeSine (f.dir.getChildFile ("c5.wav"), hzOf (72), 1.0);
    const auto inst = synth::sfz::load (writeSfz (f.dir,
        "<region> sample=c4.wav lokey=48 hikey=66 pitch_keycenter=60\n"
        "<region> sample=c5.wav lokey=67 hikey=84 pitch_keycenter=72\n"
        "<region> sample=c4.wav key=40 pitch_keycenter=40 tune=50\n"
        "<region> sample=c4.wav lokey=20 hikey=30 pitch_keycenter=25 pitch_keytrack=0\n"));
    REQUIRE (inst != nullptr);
    for (const auto note : { 48, 55, 60, 66, 67, 72, 79, 84 })
    {
        SfzPlayer p (inst.get());
        p.on (note);
        const auto out = p.render (0.2);
        INFO ("note " << note);
        CHECK_THAT (frequency (out[0], 960, out[0].size()), WithinAbs (hzOf (note), hzOf (note) * 0.0005));
    }
    {
        SfzPlayer p (inst.get());   // TUNE 50 cents: key 40 sounds C4 a quarter tone up
        p.on (40);
        const auto out = p.render (0.2);
        CHECK_THAT (frequency (out[0], 960, out[0].size()), WithinAbs (hzOf (60) * std::exp2 (0.5 / 12.0), 0.2));
    }
    {
        SfzPlayer p (inst.get());   // PITCH_KEYTRACK 0: every key of 20-30 plays the sample as recorded (C4)
        p.on (22);
        const auto out = p.render (0.2);
        CHECK_THAT (frequency (out[0], 960, out[0].size()), WithinAbs (hzOf (60), 0.2));
    }
    {
        SfzPlayer p (inst.get());   // the oscillator's TRANSPOSE and FINE move it as any wave
        p.osc().transpose = 7.0f;
        p.osc().fineCents = -30.0f;
        p.on (60);
        const auto out = p.render (0.2);
        CHECK_THAT (frequency (out[0], 960, out[0].size()), WithinAbs (hzOf (60) * std::exp2 (6.7 / 12.0), 0.2));
    }
    {
        SfzPlayer p (inst.get());   // a key no region plays: silence
        p.on (100);
        const auto out = p.render (0.1);
        CHECK (rms (out[0], 0, out[0].size()) == 0.0);
    }
}

TEST_CASE ("SFZ: flex pitch envelopes bend a note as the koto's presses do; their sustain point waits for the release (1.2.0)", "[sfz]")
{
    Folder f;
    writeSine (f.dir.getChildFile ("tone.wav"), 480.0, 3.0);
    // Tsuki-iro as Unreal Instruments' koto writes it: two envelopes at levels the file gives as -200 / -100 (read as
    // -1, the end of the range), +200 cents on the first and -200 on the second, so together they rest at 0, push up a
    // whole tone after 0.1 s and let go again after 0.3 s. Times on another controller at its starting value.
    const auto inst = synth::sfz::load (writeSfz (f.dir,
        "<control> set_cc26=127\n"
        "<group> eg15_pitch=200 eg15_sustain=2 eg15_time0=0 eg15_level0=-200 eg15_curve0=4 eg15_time1=0.05 eg15_time1_oncc26=0.05\n"
        " eg15_level1=-100 eg15_time2=0.1 eg15_level2=0 eg15_curve2=4\n"
        " eg16_pitch=-200 eg16_sustain=2 eg16_time0=0 eg16_level0=-200 eg16_time1=0.3 eg16_level1=-100 eg16_time2=0.1 eg16_level2=0\n"
        "<region> sample=tone.wav key=60 pitch_keycenter=60\n"
        "<group>\n"
        "<region> sample=tone.wav key=62 pitch_keycenter=62 eg1_pitch=1200 eg1_sustain=1 eg1_time0=0 eg1_level0=0"
        " eg1_time1=0.05 eg1_level1=1 eg1_time2=0.1 eg1_level2=0 eg1_curve2=5\n"));
    REQUIRE (inst != nullptr);
    const auto at = [] (double seconds) { return (size_t) (seconds * sampleRate); };
    {
        SfzPlayer p (inst.get());
        p.on (60);
        const auto out = p.render (0.8);
        const auto cents = [&] (double from, double to) { return 1200.0 * std::log2 (frequency (out[0], at (from), at (to)) / 480.0); };
        CHECK_THAT (cents (0.01, 0.09), WithinAbs (0.0, 1.0));     // resting on the note
        CHECK_THAT (cents (0.21, 0.29), WithinAbs (200.0, 1.0));   // pushed up a whole tone
        CHECK_THAT (cents (0.45, 0.75), WithinAbs (0.0, 1.0));     // let go
        const auto rising = cents (0.11, 0.19);                    // on the way up: between, held low first (squared)
        CHECK (rising > 5.0);
        CHECK (rising < 100.0);
    }
    {
        // Held at the sustain point (an octave up) until the key lets go, then back down over 0.1 s.
        SfzPlayer p (inst.get());
        p.settings.amp.envelope.releaseMs = 2000.0f;
        p.on (62);
        auto held = p.render (0.6);
        const auto hz = 480.0 * 2.0;
        CHECK_THAT (frequency (held[0], at (0.1), at (0.6)), WithinAbs (hz, 0.5));
        p.off (62);
        const auto after = p.render (0.4);
        CHECK_THAT (frequency (after[0], at (0.15), at (0.4)), WithinAbs (480.0, 0.3));
    }
}

TEST_CASE ("SFZ: PITCHLFO and PITCHEG move a note; DELAY and DELAY_CCn hold it back (1.2.0)", "[sfz]")
{
    Folder f;
    writeSine (f.dir.getChildFile ("tone.wav"), 480.0, 3.0);
    const auto inst = synth::sfz::load (writeSfz (f.dir,
        "<control> set_cc24=127 set_cc20=127\n"
        "<region> sample=tone.wav key=60 pitch_keycenter=60 pitchlfo_depth=100 pitchlfo_freq=1 pitchlfo_freqcc24=3 pitchlfo_delay=0.2\n"
        "<region> sample=tone.wav key=62 pitch_keycenter=62 pitcheg_depth=1200 pitcheg_delay=0.1 pitcheg_attack=0.1 pitcheg_sustain=100\n"
        "<region> sample=tone.wav key=64 pitch_keycenter=64 delay=0.1 delay_cc20=0.1\n"));
    REQUIRE (inst != nullptr);
    const auto at = [] (double seconds) { return (size_t) (seconds * sampleRate); };
    {
        // 4 Hz (1 + 3 x cc24 at 127), +-100 cents, after 0.2 s.
        SfzPlayer p (inst.get());
        p.on (60);
        const auto out = p.render (1.2);
        CHECK_THAT (frequency (out[0], at (0.01), at (0.19)), WithinAbs (480.0, 0.2));
        CHECK_THAT (frequency (out[0], at (0.2), at (1.2)), WithinAbs (480.0, 2.0));   // four whole cycles: centred
        const auto up = 1200.0 * std::log2 (frequency (out[0], at (0.2 + 0.035), at (0.2 + 0.09)) / 480.0);
        const auto down = 1200.0 * std::log2 (frequency (out[0], at (0.2 + 0.16), at (0.2 + 0.215)) / 480.0);
        CHECK (up > 80.0);
        CHECK (up < 101.0);
        CHECK (down < -80.0);
        CHECK (down > -101.0);
    }
    {
        // An octave up by 0.2 s, held there (SUSTAIN 100%).
        SfzPlayer p (inst.get());
        p.on (62);
        const auto out = p.render (0.6);
        CHECK_THAT (frequency (out[0], at (0.01), at (0.09)), WithinAbs (480.0, 0.3));
        CHECK_THAT (frequency (out[0], at (0.25), at (0.6)), WithinAbs (960.0, 0.5));
    }
    {
        // Silent for 0.2 s (DELAY 0.1 + DELAY_CC20 0.1 at 127), then the sample from its start.
        SfzPlayer p (inst.get());
        p.on (64);
        const auto out = p.render (0.5);
        CHECK (rms (out[0], 0, at (0.195)) == 0.0);
        CHECK (rms (out[0], at (0.21), at (0.5)) > 0.2);
        CHECK_THAT (frequency (out[0], at (0.22), at (0.5)), WithinAbs (480.0, 0.3));
    }
}

TEST_CASE ("SFZ: SFZ KEY plays one key's samples, at their own pitch, from every key (0.81.0)", "[sfz]")
{
    // A drum kit maps each drum to a key; SFZ KEY lets any key play the snare (key 40 here, a C4 "drum").
    Folder f;
    writeSine (f.dir.getChildFile ("snare.wav"), hzOf (60), 1.0);
    writeSine (f.dir.getChildFile ("kick.wav"), hzOf (36), 1.0);
    const auto inst = synth::sfz::load (writeSfz (f.dir,
        "<region> sample=snare.wav key=40 pitch_keycenter=60 pitch_keytrack=0\n"
        "<region> sample=kick.wav key=36 pitch_keycenter=36\n"));
    REQUIRE (inst != nullptr);
    for (const auto note : { 30, 52, 60, 77 })
    {
        SfzPlayer p (inst.get());
        p.osc().sfzKey = 40;
        p.on (note);
        const auto out = p.render (0.2);
        INFO ("note " << note);
        CHECK_THAT (frequency (out[0], 960, out[0].size()), WithinAbs (hzOf (60), 0.2));
    }
    {
        SfzPlayer p (inst.get());   // a tracking sample (keytrack 1) plays as recorded too: the key's pitch, not the note's
        p.osc().sfzKey = 36;
        p.on (64);
        const auto out = p.render (0.2);
        CHECK_THAT (frequency (out[0], 960, out[0].size()), WithinAbs (hzOf (36), 0.05));
    }
    {
        SfzPlayer p (inst.get());   // TRANSPOSE still moves it
        p.osc().sfzKey = 40;
        p.osc().transpose = 5.0f;
        p.on (71);
        const auto out = p.render (0.2);
        CHECK_THAT (frequency (out[0], 960, out[0].size()), WithinAbs (hzOf (65), 0.2));
    }
    // SFZ KEY TRACK (0.83.0): key 40's sample pitched by the key played, from key 40 (a 5th up at 47, an octave down at 28).
    for (const auto& [note, hz] : std::vector<std::pair<int, double>> { { 40, hzOf (60) }, { 47, hzOf (67) }, { 28, hzOf (48) } })
    {
        SfzPlayer p (inst.get());
        p.osc().sfzKey = 40;
        p.osc().sfzKeyTrack = true;
        p.on (note);
        const auto out = p.render (0.2);
        INFO ("tracked note " << note);
        CHECK_THAT (frequency (out[0], 960, out[0].size()), WithinAbs (hz, hz * 0.002));
    }
    {
        SfzPlayer p (inst.get());   // PLAYED (-1): key 52 has no region, silence
        p.on (52);
        const auto out = p.render (0.1);
        CHECK (rms (out[0], 0, out[0].size()) == 0.0);
    }
}

TEST_CASE ("SFZ: other controllers stay at their starting values: a mixer's channels, tuning and level (0.82.0)", "[sfz]")
{
    // A drum library's mixer: the close mic on CC30 (set to 127), the room on CC31 (not set: 0, so off), CC33 tunes up
    // a fifth at its start (63.5 of 127 x 1400 cents = 700), CC34 halves the close mic's level (AMPLITUDE_CC34 100 at 63.5).
    Folder f;
    writeSine (f.dir.getChildFile ("close.wav"), hzOf (60), 1.0);
    writeSine (f.dir.getChildFile ("room.wav"), hzOf (72), 1.0);
    const auto inst = synth::sfz::load (writeSfz (f.dir,
        "<control> set_cc30=127 set_cc33=127 set_cc34=127\n"
        "<region> sample=close.wav key=60 pitch_keycenter=60 locc30=1 amplitude_cc30=100 tune_cc33=700\n"
        "<region> sample=room.wav key=60 pitch_keycenter=60 locc31=1 amplitude_cc31=100\n"
        "<region> sample=close.wav key=62 pitch_keycenter=62 amplitude_cc34=50\n"));
    REQUIRE (inst != nullptr);
    CHECK (inst->regions.size() == 2);   // the room's channel is off at its start: left out
    {
        SfzPlayer p (inst.get());
        p.on (60);
        const auto out = p.render (0.2);
        CHECK_THAT (frequency (out[0], 960, out[0].size()), WithinAbs (hzOf (67), hzOf (67) * 0.001));   // up a fifth
    }
    // AMPLITUDE_CC34 50 at 127: half the level of the same sample without it.
    SfzPlayer full (inst.get()), half (inst.get());
    full.on (60);
    half.on (62);
    const auto a = full.render (0.2), b = half.render (0.2);
    CHECK_THAT (rms (b[0], 960, b[0].size()) / rms (a[0], 960, a[0].size()), WithinAbs (0.5, 0.02));
}

TEST_CASE ("SFZ: controllers through their curves; includes found from the main file's folder (0.82.2)", "[sfz]")
{
    // Big Rusty Drums: its tuning controls go through a <curve> centred on the starting value (v063 = 0), so the kit
    // plays at its recorded pitch; read straight, 63 of 127 x 1200 cents put the kick half an octave sharp. Its
    // mappings include their files from the main file's folder (sfizz's way), and the kit loaded nothing.
    Folder f;
    writeSine (f.dir.getChildFile ("kick.wav"), hzOf (60), 1.0);
    f.dir.getChildFile ("maps").createDirectory();
    f.dir.getChildFile ("maps/kick_map.sfz").replaceWithText ("#include \"maps/kick_regions.sfz\"\n");
    f.dir.getChildFile ("maps/kick_regions.sfz").replaceWithText (
        "<region> sample=kick.wav key=60 pitch_keycenter=60 tune_cc75=1200 tune_curvecc75=9\n"
        "<region> sample=kick.wav key=62 pitch_keycenter=62 tune_cc75=1200\n"
        "<region> sample=kick.wav key=64 pitch_keycenter=64 pan_cc17=100 pan_curvecc17=1\n");
    const auto inst = synth::sfz::load (writeSfz (f.dir,
        "<control> set_cc75=63 set_cc17=127\n"
        "<curve> curve_index=9 v000=-1 v063=0 v127=1\n"
        "#include \"maps/kick_map.sfz\"\n"));
    REQUIRE (inst != nullptr);
    REQUIRE (inst->regions.size() == 3);
    CHECK_THAT (inst->regions[0].tuneSemitones, WithinAbs (0.0, 1.0e-4));            // the curve's centre: as recorded
    CHECK_THAT (inst->regions[1].tuneSemitones, WithinAbs (63.0 / 127.0 * 12.0, 1.0e-3));   // no curve: straight
    CHECK_THAT (inst->regions[2].pan, WithinAbs (1.0, 1.0e-4));                       // built-in curve 1 at 127: +1
    SfzPlayer p (inst.get());
    p.on (60);
    const auto out = p.render (0.2);
    CHECK_THAT (frequency (out[0], 960, out[0].size()), WithinAbs (hzOf (60), hzOf (60) * 0.001));
}

TEST_CASE ("SFZ: SET_HDCCn starts a controller in high resolution; the orchestra's piano is centred (1.64.0)", "[sfz]")
{
    // The orchestra's grand piano: PAN_ONCC10=100 through built-in curve 1 (-1 to 1), CC10 set to 0.5 by SET_HDCC10.
    // Read as 0 it was hard left; at 0.5 both sides play the same.
    Folder f;
    writeSine (f.dir.getChildFile ("piano.wav"), hzOf (60), 0.5);
    const auto inst = synth::sfz::load (writeSfz (f.dir,
        "<control> set_hdcc10=0.5 set_hdcc1=1\n"
        "<global> pan_oncc10=100 pan_curvecc10=1\n"
        "<region> sample=piano.wav key=60 pitch_keycenter=60\n"));
    REQUIRE (inst != nullptr);
    REQUIRE (inst->regions.size() == 1);
    CHECK (std::abs (inst->regions[0].pan) < 0.01f);
    CHECK (inst->setCc1 == 127);
    SfzPlayer p (inst.get());
    p.on (60);
    const auto out = p.render (0.3);
    CHECK_THAT (rms (out[1], 960, out[1].size()) / rms (out[0], 960, out[0].size()), WithinAbs (1.0, 0.02));
}

TEST_CASE ("SFZ: CUTOFF on another controller at its starting value; TRIGGER=LEGATO layers left out (0.83.0)", "[sfz]")
{
    // Squidpipes: a 250 Hz one-pole opened to 6000 cents more (32x: 8 kHz) by CC120, set to 127; its slurred-note layers
    // (TRIGGER=LEGATO) are the same recordings started later, which would double every note here.
    Folder f;
    writeSine (f.dir.getChildFile ("pipe.wav"), hzOf (60), 1.0);
    const auto inst = synth::sfz::load (writeSfz (f.dir,
        "<control> set_cc120=127\n"
        "<global> fil_type=lpf_1p cutoff=250 cutoff_oncc120=6000\n"
        "<region> sample=pipe.wav key=60 pitch_keycenter=60 trigger=first\n"
        "<region> sample=pipe.wav key=60 pitch_keycenter=60 trigger=legato offset=2000\n"));
    REQUIRE (inst != nullptr);
    REQUIRE (inst->regions.size() == 1);
    CHECK_THAT (inst->regions[0].cutoff, WithinAbs (8000.0, 1.0));
    CHECK_FALSE (inst->regions[0].release);
    CHECK (inst->problems.joinIntoString (" ").contains ("legato"));
}

TEST_CASE ("SFZ: samples at another rate play at their pitch; stereo samples keep their sides; PAN", "[sfz]")
{
    Folder f;
    writeSine (f.dir.getChildFile ("44k.wav"), hzOf (60), 0.5, 0.5f, 44100.0, 2);
    const auto inst = synth::sfz::load (writeSfz (f.dir, "<region> sample=44k.wav lokey=0 hikey=80 pitch_keycenter=60\n"
                                                         "<region> sample=44k.wav key=90 pitch_keycenter=90 pan=100\n"));
    REQUIRE (inst != nullptr);
    SfzPlayer p (inst.get());
    p.on (60);
    const auto out = p.render (0.3);
    CHECK_THAT (frequency (out[0], 960, out[0].size()), WithinAbs (hzOf (60), 0.1));
    CHECK_THAT (rms (out[1], 960, out[1].size()) / rms (out[0], 960, out[0].size()), WithinAbs (0.5, 0.01));

    SfzPlayer right (inst.get());
    right.on (90);
    const auto panned = right.render (0.3);
    CHECK (rms (panned[0], 960, panned[0].size()) < 1e-6);
    CHECK (rms (panned[1], 960, panned[1].size()) > 0.05);
}

TEST_CASE ("SFZ: velocity layers, AMP_VELTRACK, VOLUME and AMPLITUDE", "[sfz]")
{
    Folder f;
    writeSine (f.dir.getChildFile ("soft.wav"), hzOf (60), 0.5);
    writeSine (f.dir.getChildFile ("hard.wav"), hzOf (67), 0.5);
    const auto inst = synth::sfz::load (writeSfz (f.dir,
        "<region> sample=soft.wav lokey=0 hikey=70 lovel=1 hivel=80 pitch_keycenter=60 amp_veltrack=0\n"
        "<region> sample=hard.wav lokey=0 hikey=70 lovel=81 hivel=127 pitch_keycenter=60 amp_veltrack=0 volume=-6 amplitude=50\n"
        "<region> sample=soft.wav key=80 pitch_keycenter=80\n"));
    REQUIRE (inst != nullptr);
    const auto play = [&] (int note, float velocity)
    {
        SfzPlayer p (inst.get());
        p.on (note, velocity);
        return p.render (0.3);
    };
    const auto soft = play (60, 0.5f), hard = play (60, 1.0f);
    CHECK_THAT (frequency (soft[0], 960, soft[0].size()), WithinAbs (hzOf (60), 0.2));   // the soft layer's sample
    CHECK_THAT (frequency (hard[0], 960, hard[0].size()), WithinAbs (hzOf (67), 0.3));   // the hard one's (recorded a fifth up)
    // -6 dB and 50%: about -12 dB under the soft layer (amp_veltrack 0: velocity doesn't change the level).
    CHECK_THAT (db (rms (hard[0], 960, hard[0].size()) / rms (soft[0], 960, soft[0].size())), WithinAbs (-12.0, 0.1));

    // AMP_VELTRACK 100% (the default): velocity squared.
    const auto full = play (80, 1.0f), half = play (80, 64.0f / 127.0f);
    CHECK_THAT (rms (half[0], 960, half[0].size()) / rms (full[0], 960, full[0].size()),
                WithinAbs (std::pow (64.0 / 127.0, 2.0), 0.005));
}

TEST_CASE ("SFZ: AMP_VELCURVE_N sets each layer's level by velocity, straight between its points", "[sfz]")
{
    // 0.81.0 (Sam's Sonor's layers): AMP_VELCURVE_50=1 on a layer for velocities 1-50 plays velocity 25 at half level
    // and 50 at full (from (0, 0)); a point at 64 = 0.25 then (127, 1) where not given; AMP_VELTRACK is replaced.
    Folder f;
    writeSine (f.dir.getChildFile ("tone.wav"), hzOf (60), 0.5);
    const auto inst = synth::sfz::load (writeSfz (f.dir,
        "<region> sample=tone.wav key=60 lovel=1 hivel=50 amp_velcurve_50=1\n"
        "<region> sample=tone.wav key=62 pitch_keycenter=62 amp_velcurve_64=0.25 amp_veltrack=0\n"
        "<region> sample=tone.wav key=64 pitch_keycenter=64 amp_velcurve_0=0.5 amp_velcurve_127=0.5\n"));
    REQUIRE (inst != nullptr);
    const auto level = [&] (int note, int velocity)
    {
        SfzPlayer p (inst.get());
        p.on (note, (float) velocity / 127.0f);
        const auto out = p.render (0.2);
        return rms (out[0], 960, out[0].size());
    };
    const auto top = level (60, 50);
    REQUIRE (top > 0.01);
    CHECK_THAT (level (60, 25) / top, WithinAbs (0.5, 0.01));
    CHECK_THAT (level (60, 10) / top, WithinAbs (0.2, 0.01));
    // Points (0, 0), (64, 0.25), (127, 1): velocity 32 at 0.125, 64 at 0.25, 96 halfway from 0.25 to 1.
    const auto full = level (62, 127);
    CHECK_THAT (level (62, 64) / full, WithinAbs (0.25, 0.01));
    CHECK_THAT (level (62, 32) / full, WithinAbs (0.125, 0.01));
    CHECK_THAT (level (62, 96) / full, WithinAbs (0.25 + 0.75 * 32.0 / 63.0, 0.01));
    // Given at both ends: flat.
    CHECK_THAT (level (64, 20) / level (64, 120), WithinAbs (1.0, 0.01));
}

TEST_CASE ("SFZ: loops hold a note for as long as it's held; LOOP_SUSTAIN lets go at the release; a WAV's own loop", "[sfz]")
{
    // 480 Hz at 48 kHz: 100 samples a cycle, so a loop of whole cycles is seamless. 0.5 s long; the loop 0.1-0.3 s.
    Folder f;
    writeSine (f.dir.getChildFile ("tone.wav"), 480.0, 0.5);
    const auto loopStart = 4800, loopEnd = 4800 + 9600 - 1;
    const auto make = [&] (const juce::String& extra)
    {
        auto inst = synth::sfz::load (writeSfz (f.dir, "<region> sample=tone.wav key=60 amp_veltrack=0 " + extra + "\n",
                                                "t" + juce::String (juce::Random::getSystemRandom().nextInt (1000000)) + ".sfz"));
        REQUIRE (inst != nullptr);
        return inst;
    };
    const auto sustained = [&] (const synth::sfz::Instrument& inst, double holdSeconds, double totalSeconds, float releaseMs)
    {
        SfzPlayer p (&inst);
        p.settings.amp.envelope.releaseMs = releaseMs;
        p.on (60, 1.0f);
        auto held = p.render (holdSeconds);
        p.off (60);
        auto rest = p.render (totalSeconds - holdSeconds);
        held[0].insert (held[0].end(), rest[0].begin(), rest[0].end());
        return held[0];
    };
    const auto at = [] (double seconds) { return (size_t) (seconds * sampleRate); };

    // No loop: the note ends with its recording (0.5 s), however long it's held.
    {
        const auto plain = sustained (*make (""), 2.0, 2.2, 50.0f);
        CHECK (rms (plain, at (1.0), at (1.5)) < 1.0e-6);
    }
    // LOOP_CONTINUOUS: still the tone at 1.5 s, at its level and pitch, without a click at the turns (the loop's
    // whole cycles meet: every sample within the sine's own range and no jump bigger than a sine's step).
    {
        const auto inst = make ("loop_mode=loop_continuous loop_start=" + juce::String (loopStart) + " loop_end=" + juce::String (loopEnd));
        REQUIRE (inst->regions[0].loops());
        CHECK_FALSE (inst->streamed);   // kept whole in memory
        const auto looped = sustained (*inst, 2.0, 2.2, 50.0f);
        CHECK_THAT (rms (looped, at (1.0), at (1.5)), WithinAbs (0.5 / std::sqrt (2.0), 0.002));
        CHECK_THAT (levelAt (looped, 480.0, at (1.0), at (0.5)), WithinAbs (0.5, 0.005));
        auto biggestStep = 0.0f;
        for (auto i = at (0.05); i < at (1.9); ++i)
            biggestStep = juce::jmax (biggestStep, std::abs (looped[i] - looped[i - 1]));
        CHECK (biggestStep < 0.5f * (float) (juce::MathConstants<double>::twoPi * 480.0 / sampleRate) * 1.05f);
        // ...and it keeps going through a long AMP release.
        const auto longRelease = sustained (*inst, 1.0, 2.0, 3000.0f);
        CHECK (rms (longRelease, at (1.6), at (1.9)) > 0.05);
    }
    // A loop with no LOOP_START / LOOP_END runs over the whole recording, to its last frame.
    {
        const auto inst = make ("loop_mode=loop_continuous");
        REQUIRE (inst->regions[0].loops());
        CHECK (inst->regions[0].loopStart == 0);
        CHECK (inst->regions[0].loopEnd == 24000 - 1);
        const auto whole = sustained (*inst, 2.0, 2.2, 50.0f);
        CHECK_THAT (levelAt (whole, 480.0, at (1.0), at (0.5)), WithinAbs (0.5, 0.005));
    }
    // LOOP_SUSTAIN: loops while held; let go, it plays on past the loop to the recording's end (0.2 s on), then stops,
    // even under a long AMP release.
    {
        const auto inst = make ("loop_mode=loop_sustain loop_start=" + juce::String (loopStart) + " loop_end=" + juce::String (loopEnd));
        const auto out = sustained (*inst, 1.0, 2.0, 3000.0f);
        CHECK (rms (out, at (0.8), at (0.95)) > 0.3);
        CHECK (rms (out, at (1.5), at (1.9)) < 1.0e-6);
    }
    // The file's own loop (a WAV "smpl" chunk) loops without LOOP_MODE; LOOP_MODE=no_loop turns it off.
    {
        const auto file = f.dir.getChildFile ("smpl.wav");
        const auto frames = 24000;
        juce::AudioBuffer<float> buffer (1, frames);
        for (int i = 0; i < frames; ++i)
            buffer.setSample (0, i, 0.5f * (float) std::sin (juce::MathConstants<double>::twoPi * 480.0 * i / sampleRate));
        juce::WavAudioFormat wav;
        std::unique_ptr<juce::OutputStream> stream (file.createOutputStream().release());
        const std::unordered_map<juce::String, juce::String> meta { { "NumSampleLoops", "1" }, { "Loop0Start", juce::String (loopStart) },
                                                                   { "Loop0End", juce::String (loopEnd) }, { "Loop0Type", "0" } };
        auto writer = wav.createWriterFor (stream, juce::AudioFormatWriterOptions().withSampleRate (sampleRate).withNumChannels (1)
                                                       .withBitsPerSample (32).withMetadataValues (meta)
                                                       .withSampleFormat (juce::AudioFormatWriterOptions::SampleFormat::floatingPoint));
        REQUIRE (writer != nullptr);
        writer->writeFromAudioSampleBuffer (buffer, 0, frames);
        writer.reset();
        const auto own = synth::sfz::load (writeSfz (f.dir, "<region> sample=smpl.wav key=60 amp_veltrack=0\n", "own.sfz"));
        REQUIRE (own != nullptr);
        CHECK (own->regions[0].loops());
        CHECK (own->regions[0].loopStart == loopStart);
        CHECK (own->regions[0].loopEnd == loopEnd);
        CHECK (rms (sustained (*own, 2.0, 2.2, 50.0f), at (1.0), at (1.5)) > 0.3);
        const auto off = synth::sfz::load (writeSfz (f.dir, "<region> sample=smpl.wav key=60 loop_mode=no_loop\n", "off.sfz"));
        REQUIRE (off != nullptr);
        CHECK_FALSE (off->regions[0].loops());
    }
    // (1.12.0) Zampler's Starwave: a 24-bit mono WAV with an odd number of frames, its smpl chunk written straight
    // after the odd-sized data chunk with no pad byte (RIFF wants one). Its loop is found all the same; and with the
    // pad byte, as before.
    for (const auto pad : { false, true })
    {
        INFO ("pad byte " << (pad ? "written" : "missing"));
        const int frames = 24001;
        juce::MemoryOutputStream data;
        for (int i = 0; i < frames; ++i)
        {
            const auto v = (int) std::lround (0.5 * 8388607.0 * std::sin (juce::MathConstants<double>::twoPi * 480.0 * i / sampleRate));
            data.writeByte ((char) (v & 0xff));
            data.writeByte ((char) ((v >> 8) & 0xff));
            data.writeByte ((char) ((v >> 16) & 0xff));
        }
        juce::MemoryOutputStream smpl;
        for (const auto word : { 0, 0, 0, 60, 0, 0, 0, 1, 0, /* the loop: */ 0, 0, (int) loopStart, (int) loopEnd, 0, 0 })
            smpl.writeInt (word);
        juce::MemoryOutputStream out;
        const auto dataSize = (int) data.getDataSize();
        out.write ("RIFF", 4);
        out.writeInt (4 + 24 + 8 + dataSize + (pad ? 1 : 0) + 8 + (int) smpl.getDataSize());
        out.write ("WAVEfmt ", 8);
        out.writeInt (16);
        out.writeShort (1);
        out.writeShort (1);
        out.writeInt ((int) sampleRate);
        out.writeInt ((int) sampleRate * 3);
        out.writeShort (3);
        out.writeShort (24);
        out.write ("data", 4);
        out.writeInt (dataSize);
        out.write (data.getData(), data.getDataSize());
        if (pad)
            out.writeByte (0);
        out.write ("smpl", 4);
        out.writeInt ((int) smpl.getDataSize());
        out.write (smpl.getData(), smpl.getDataSize());
        const auto file = f.dir.getChildFile (pad ? "padded.wav" : "unpadded.wav");
        file.replaceWithData (out.getData(), out.getDataSize());
        const auto inst = synth::sfz::load (writeSfz (f.dir, "<region> sample=" + file.getFileName() + " key=60 amp_veltrack=0\n",
                                                     pad ? "padded.sfz" : "unpadded.sfz"));
        REQUIRE (inst != nullptr);
        CHECK (inst->regions[0].loops());
        CHECK (inst->regions[0].loopStart == loopStart);
        CHECK (inst->regions[0].loopEnd == loopEnd);
        CHECK (rms (sustained (*inst, 2.0, 2.2, 50.0f), at (1.0), at (1.5)) > 0.3);
    }
}

TEST_CASE ("SFZ: velocity crossfades (XFIN / XFOUT_LOVEL / HIVEL) blend layers, equal power or straight", "[sfz]")
{
    // A soft layer at 480 Hz fading out from velocity 40 to 100, a loud one at 720 Hz fading in across the same.
    Folder f;
    writeSine (f.dir.getChildFile ("soft.wav"), 480.0, 0.5);
    writeSine (f.dir.getChildFile ("loud.wav"), 720.0, 0.5);
    const auto levels = [&] (const juce::String& curve, int velocity127)
    {
        const auto inst = synth::sfz::load (writeSfz (f.dir,
            "<group> key=60 amp_veltrack=0 " + curve + "\n"
            "<region> sample=soft.wav xfout_lovel=40 xfout_hivel=100\n"
            "<region> sample=loud.wav xfin_lovel=40 xfin_hivel=100\n", curve.isEmpty() ? "p.sfz" : "g.sfz"));
        REQUIRE (inst != nullptr);
        SfzPlayer p (inst.get());
        p.on (60, (float) velocity127 / 127.0f);
        const auto out = p.render (0.3);
        return std::make_pair (levelAt (out[0], 480.0, 960, 9600) / 0.5, levelAt (out[0], 720.0, 960, 9600) / 0.5);
    };
    // Below the fades: the soft layer alone; above: the loud one alone.
    auto [soft, loud] = levels ("", 30);
    CHECK_THAT (soft, WithinAbs (1.0, 0.01));
    CHECK (loud < 0.001);
    std::tie (soft, loud) = levels ("", 110);
    CHECK (soft < 0.001);
    CHECK_THAT (loud, WithinAbs (1.0, 0.01));
    // Halfway (velocity 70): equal power, each sqrt (1/2) (their powers add to one); straight (XF_VELCURVE=gain), each 1/2.
    std::tie (soft, loud) = levels ("", 70);
    CHECK_THAT (soft, WithinAbs (std::sqrt (0.5), 0.01));
    CHECK_THAT (loud, WithinAbs (std::sqrt (0.5), 0.01));
    std::tie (soft, loud) = levels ("xf_velcurve=gain", 70);
    CHECK_THAT (soft, WithinAbs (0.5, 0.01));
    CHECK_THAT (loud, WithinAbs (0.5, 0.01));
}

TEST_CASE ("SFZ: round-robins take turns, LORAND / HIRAND by chance, LOCC64 / HICC64 by the pedal", "[sfz]")
{
    Folder f;
    writeSine (f.dir.getChildFile ("a.wav"), hzOf (60), 0.3);
    writeSine (f.dir.getChildFile ("b.wav"), hzOf (64), 0.3);
    const auto inst = synth::sfz::load (writeSfz (f.dir,
        "<group> pitch_keycenter=60 lokey=50 hikey=70 seq_length=2\n"
        "<region> sample=a.wav seq_position=1\n<region> sample=b.wav seq_position=2\n"
        "<group> pitch_keycenter=80 lokey=80 hikey=80\n"
        "<region> sample=a.wav lorand=0 hirand=0.5\n<region> sample=b.wav lorand=0.5 hirand=1\n"
        "<group> pitch_keycenter=90 key=90\n"
        "<region> sample=a.wav hicc64=63\n<region> sample=b.wav locc64=64\n"));
    REQUIRE (inst != nullptr);
    SfzPlayer p (inst.get());
    std::vector<double> heard;
    for (int k = 0; k < 4; ++k)
    {
        p.on (60);
        const auto out = p.render (0.2);
        heard.push_back (frequency (out[0], 960, out[0].size()));
        p.off (60);
        p.render (0.2);
    }
    CHECK_THAT (heard[0], WithinAbs (hzOf (60), 0.3));
    CHECK_THAT (heard[1], WithinAbs (hzOf (64), 0.3));
    CHECK_THAT (heard[2], WithinAbs (hzOf (60), 0.3));
    CHECK_THAT (heard[3], WithinAbs (hzOf (64), 0.3));

    // LORAND / HIRAND: over many notes, both halves of the chance play, one at a time.
    int low = 0, high = 0;
    SfzPlayer r (inst.get());
    for (int k = 0; k < 40; ++k)
    {
        r.on (80);
        const auto out = r.render (0.06);
        const auto hz = frequency (out[0], 480, out[0].size());
        low += std::abs (hz - hzOf (60)) < 2.0 ? 1 : 0;    // (each region's key is its own: the sample's pitch)
        high += std::abs (hz - hzOf (64)) < 2.0 ? 1 : 0;
        r.off (80);
        r.render (0.1);
    }
    CHECK (low + high == 40);
    CHECK (low > 8);
    CHECK (high > 8);

    // The sustain pedal chooses between the two regions of key 90.
    SfzPlayer pedal (inst.get());
    pedal.on (90);
    auto out = pedal.render (0.2);
    CHECK_THAT (frequency (out[0], 960, out[0].size()), WithinAbs (hzOf (60), 0.5));
    pedal.off (90);
    pedal.render (0.2);
    pedal.midi (juce::MidiMessage::controllerEvent (1, 64, 127));
    pedal.render (0.01);
    pedal.on (90);
    out = pedal.render (0.2);
    CHECK_THAT (frequency (out[0], 960, out[0].size()), WithinAbs (hzOf (64), 0.5));
}

TEST_CASE ("SFZ: release samples play when the note lets go (after the pedal), quieter by RT_DECAY, past the AMP", "[sfz]")
{
    Folder f;
    writeSine (f.dir.getChildFile ("note.wav"), hzOf (60), 2.0);
    writeSine (f.dir.getChildFile ("rel.wav"), hzOf (72), 0.4);
    const auto inst = synth::sfz::load (writeSfz (f.dir,
        "<region> sample=note.wav pitch_keycenter=60\n"
        "<region> sample=rel.wav pitch_keycenter=60 trigger=release rt_decay=10\n"));
    REQUIRE (inst != nullptr);
    CHECK (inst->hasRelease);

    const auto releaseLevel = [&] (double heldSeconds, bool pedal)
    {
        SfzPlayer p (inst.get());
        p.settings.amp.envelope.releaseMs = 5.0f;   // the note itself gone at once...
        if (pedal)
            p.midi (juce::MidiMessage::controllerEvent (1, 64, 127));
        p.on (60);
        auto held = p.render (heldSeconds);
        // While held: only the note (C4), no release sample (C5).
        CHECK (levelAt (held[0], hzOf (72), held[0].size() / 2, held[0].size() / 2) < 1e-4);
        p.off (60);
        auto after = p.render (0.2);
        if (pedal)
        {
            // The pedal holds the note: still no release sample.
            CHECK (levelAt (after[0], hzOf (72), 4800, 4800) < 1e-4);
            p.midi (juce::MidiMessage::controllerEvent (1, 64, 0));
            after = p.render (0.2);
        }
        // ...but its release sample plays its 0.4 s through (past the AMP's 5 ms release), at C5.
        return levelAt (after[0], hzOf (72), 2400, 4800);
    };
    const auto shortHeld = releaseLevel (0.5, false), longHeld = releaseLevel (1.5, false);
    CHECK (shortHeld > 0.1);
    // RT_DECAY 10 dB a second: held a second longer, 10 dB quieter.
    CHECK_THAT (db (longHeld / shortHeld), WithinAbs (-10.0, 0.3));
    CHECK (releaseLevel (0.5, true) > 0.05);
}

TEST_CASE ("SFZ: AMPEG_RELEASE longer than the AMP's lets a sample ring on after its key (undamped strings)", "[sfz]")
{
    Folder f;
    writeSine (f.dir.getChildFile ("ring.wav"), hzOf (60), 3.0);
    writeSine (f.dir.getChildFile ("damped.wav"), hzOf (72), 3.0);
    const auto inst = synth::sfz::load (writeSfz (f.dir,
        "<region> sample=ring.wav key=60 ampeg_release=3\n"
        "<region> sample=damped.wav key=72 ampeg_release=0.01\n"));
    REQUIRE (inst != nullptr);
    CHECK_THAT (inst->regions[0].releaseSeconds, WithinAbs (3.0, 1e-6));
    const auto play = [&] (int key)
    {
        SfzPlayer p (inst.get());
        p.settings.amp.envelope.releaseMs = 50.0f;
        p.on (key);
        const auto held = p.render (0.5);
        p.off (key);
        const auto after = p.render (0.6);
        return std::pair { rms (held[0], 12000, 24000), rms (after[0], 21600, 26400) };   // 0.45-0.55 s after the release
    };
    const auto [ringHeld, ringAfter] = play (60);
    // Falling 60 dB in 3 s: half a second on, about 10 dB down (the AMP's 50 ms release didn't cut it).
    CHECK_THAT (db (ringAfter / ringHeld), WithinAbs (-10.0, 1.0));
    const auto [dampedHeld, dampedAfter] = play (72);
    CHECK (dampedHeld > 0.1);
    CHECK (dampedAfter < 1.0e-6);   // shorter than the AMP's: the AMP ends it
}

TEST_CASE ("SFZ: LOOP_MODE=one_shot plays the whole sample from a tap (1.54.0)", "[sfz]")
{
    // A phrase played from a key: let go after 0.1 s, the sample still plays its 1.5 s through, at its level, and
    // stops at its end; without one_shot the AMP's 50 ms release cuts it.
    Folder f;
    writeSine (f.dir.getChildFile ("phrase.wav"), hzOf (60), 1.5);
    const auto inst = synth::sfz::load (writeSfz (f.dir,
        "<region> sample=phrase.wav key=60 loop_mode=one_shot\n"
        "<region> sample=phrase.wav key=72 pitch_keycenter=72 loop_mode=no_loop\n"));
    REQUIRE (inst != nullptr);
    CHECK (inst->regions[0].oneShot);
    CHECK_FALSE (inst->regions[1].oneShot);
    CHECK_FALSE (inst->regions[0].loops());
    const auto play = [&] (int key)
    {
        SfzPlayer p (inst.get());
        p.settings.amp.envelope.releaseMs = 50.0f;
        p.on (key);
        const auto held = p.render (0.1);
        p.off (key);
        const auto after = p.render (2.0);
        // 0.7-0.9 s into the sample (0.6-0.8 s after letting go), and after its end (1.6-1.9 s in).
        return std::tuple { rms (held[0], 1200, 3600), rms (after[0], 28800, 38400), rms (after[0], 72000, 86400) };
    };
    const auto [shotHeld, shotLater, shotEnded] = play (60);
    CHECK (shotHeld > 0.1);
    CHECK_THAT (db (shotLater / shotHeld), WithinAbs (0.0, 0.5));   // played on at its level, not falling
    CHECK (shotEnded < 1.0e-6);                                      // and ended with the sample
    const auto [plainHeld, plainLater, plainEnded] = play (72);
    CHECK (plainHeld > 0.1);
    CHECK (plainLater < 1.0e-6);   // the AMP ends it
    (void) plainEnded;
}

TEST_CASE ("SFZ: the sustain pedal plays its own sounds (ON_LOCC64 / ON_HICC64), keys don't", "[sfz]")
{
    Folder f;
    writeSine (f.dir.getChildFile ("note.wav"), hzOf (60), 1.0);
    writeSine (f.dir.getChildFile ("down.wav"), 1500.0, 0.3);
    writeSine (f.dir.getChildFile ("up.wav"), 3200.0, 0.3);
    const auto inst = synth::sfz::load (writeSfz (f.dir,
        "<region> sample=note.wav pitch_keycenter=60\n"
        "<group> lokey=-1 hikey=-1 on_locc64=126 on_hicc64=127\n<region> sample=down.wav\n"
        "<group> lokey=-1 hikey=-1 on_locc64=0 on_hicc64=1\n<region> sample=up.wav\n"));
    REQUIRE (inst != nullptr);
    CHECK (inst->hasPedalSounds);
    CHECK (inst->regions.size() == 3);
    SfzPlayer p (inst.get());
    p.midi (juce::MidiMessage::controllerEvent (1, 64, 127));
    const auto down = p.render (0.2);
    CHECK (levelAt (down[0], 1500.0, 480, 4800) > 0.1);   // no note held: the pedal still sounds
    CHECK (levelAt (down[0], 3200.0, 480, 4800) < 0.01);
    p.midi (juce::MidiMessage::controllerEvent (1, 64, 0));
    const auto up = p.render (0.2);
    CHECK (levelAt (up[0], 3200.0, 480, 4800) > 0.1);
    p.render (0.5);
    p.on (60);
    const auto note = p.render (0.2);
    CHECK (levelAt (note[0], 1500.0, 480, 4800) < 0.01);   // a key plays only its note
    CHECK (levelAt (note[0], 3200.0, 480, 4800) < 0.01);
    CHECK (levelAt (note[0], hzOf (60), 480, 4800) > 0.1);
}

TEST_CASE ("SFZ: a long sample streams from disk and plays exactly as written; without a stream, its head and a fade", "[sfz][streaming]")
{
    Folder f;
    const auto written = writeSine (f.dir.getChildFile ("long.wav"), 333.0, 3.0, 0.5f);
    const auto inst = synth::sfz::load (writeSfz (f.dir, "<region> sample=long.wav pitch_keycenter=60\n"));
    REQUIRE (inst != nullptr);
    CHECK (inst->streamed);
    CHECK (inst->samples[0]->headFrames == 12000);

    // Bouncing (waits for the disk): every sample as in the file, the head and the streamed rest alike.
    {
        synth::sfz::Streamer streamer;
        SfzPlayer p (inst.get(), &streamer, true);
        p.on (60);
        const auto out = p.render (3.2);
        const auto k = out[0][1000] / written[1000];
        auto worst = 0.0f;
        for (size_t i = 100; i < written.size(); ++i)
            worst = juce::jmax (worst, std::abs (out[0][i] - k * written[i]));
        CHECK (worst < 1e-5f);
        CHECK (rms (out[0], written.size() + 10, out[0].size()) == 0.0);   // over at the sample's end
        CHECK (streamer.getUnderruns() == 0);
    }
    // Live (never waits): the disk thread keeps ahead; nothing late.
    {
        synth::sfz::Streamer streamer;
        SfzPlayer p (inst.get(), &streamer, false);
        p.on (60);
        std::vector<float> out;
        for (int block = 0; block < (int) (3.0 * sampleRate / blockSize); ++block)
        {
            streamer.waitUntilFilled (500);
            const auto part = p.render ((double) blockSize / sampleRate);
            out.insert (out.end(), part[0].begin(), part[0].end());
        }
        CHECK (streamer.getUnderruns() == 0);
        const auto k = out[1000] / written[1000];
        auto worst = 0.0f;
        for (size_t i = 100; i < out.size(); ++i)
            worst = juce::jmax (worst, std::abs (out[i] - k * written[i]));
        CHECK (worst < 1e-5f);
        p.off (60);
        p.render (0.2);
        CHECK (streamer.getActiveStreams() == 0);   // freed when the note ended
    }
    // No streamer: the head (0.25 s), fading out over its last 5 ms, then silence.
    {
        SfzPlayer p (inst.get(), SfzPlayer::heads);
        p.on (60);
        const auto out = p.render (0.5);
        CHECK (rms (out[0], 6000, 11000) > 0.2);
        CHECK (rms (out[0], 12001, out[0].size()) == 0.0);
    }
}

TEST_CASE ("SFZ: through the synth: the FILTER, and a mono lead's new note", "[sfz]")
{
    Folder f;
    writeSine (f.dir.getChildFile ("c4.wav"), hzOf (60), 1.0);
    writeSine (f.dir.getChildFile ("hi.wav"), 3000.0, 1.0);
    const auto inst = synth::sfz::load (writeSfz (f.dir, "<region> sample=c4.wav lokey=0 hikey=70 pitch_keycenter=60\n"
                                                         "<region> sample=hi.wav key=100 pitch_keycenter=100\n"));
    REQUIRE (inst != nullptr);
    // The FILTER works on it as on any wave: a 3 kHz tone through a 300 Hz low-pass.
    SfzPlayer open (inst.get()), closed (inst.get());
    closed.osc().toFilter = true;
    closed.settings.filter.on = true;
    closed.settings.filter.cutoffHz = 300.0f;
    closed.settings.filter.keytrack = 0.0f;
    open.on (100);
    closed.on (100);
    const auto a = open.render (0.3), b = closed.render (0.3);
    CHECK (db (rms (b[0], 4800, b[0].size()) / rms (a[0], 4800, a[0].size())) < -30.0);

    // Mono: the new note's pitch (legato or restarted).
    SfzPlayer mono (inst.get());
    mono.settings.play.mode = synth::PlayMode::mono;
    mono.on (60);
    mono.render (0.2);
    mono.on (67);
    const auto out = mono.render (0.2);
    CHECK_THAT (frequency (out[0], 960, out[0].size()), WithinAbs (hzOf (67), 0.3));
}

TEST_CASE ("SFZ: CPU, 16 held notes streaming", "[sfz][cpu]")
{
    Folder f;
    for (int k = 0; k < 4; ++k)
        writeSine (f.dir.getChildFile ("n" + juce::String (k) + ".wav"), hzOf (48 + 12 * k), 6.0, 0.1f, 48000.0, 2);
    juce::String text;
    for (int k = 0; k < 4; ++k)
        text << "<region> sample=n" << k << ".wav lokey=" << (42 + 12 * k) << " hikey=" << (53 + 12 * k)
             << " pitch_keycenter=" << (48 + 12 * k) << "\n";
    const auto inst = synth::sfz::load (writeSfz (f.dir, text));
    REQUIRE (inst != nullptr);
    synth::sfz::Streamer streamer;
    SfzPlayer p (inst.get(), &streamer, true);
    p.settings.oscillators[0].toFilter = true;   // as a preset would play it, through the filter
    for (int k = 0; k < 16; ++k)
        p.on (45 + k * 3);
    p.render (0.5);
    const auto seconds = 4.0;
    const auto start = juce::Time::getMillisecondCounterHiRes();
    p.render (seconds);
    const auto share = (juce::Time::getMillisecondCounterHiRes() - start) / (seconds * 1000.0);
    WARN ("SFZ, 16 notes streaming: " << juce::String (share * 100.0, 1) << "% of a core");
    CHECK (share < 0.25);
    CHECK (streamer.getUnderruns() == 0);
}


//==============================================================================
// In the plugin: loading, presets, projects, undo, the library moving.
#include "Parameters.h"
#include "PluginProcessor.h"
#include "SampleLibraries.h"

namespace
{
    std::unique_ptr<ParagonX1AudioProcessor> makeSfzProcessor (const juce::File& presets)
    {
        auto processor = std::make_unique<ParagonX1AudioProcessor>();
        processor->useRigFolder (presets);
        processor->setPlayConfigDetails (0, 2, sampleRate, blockSize);
        processor->prepareToPlay (sampleRate, blockSize);
        processor->setNonRealtime (true);   // waits for the disk, as a bounce: the same sound every run
        return processor;
    }

    std::vector<float> playNote (ParagonX1AudioProcessor& processor, int note, double seconds)
    {
        std::vector<float> out;
        juce::AudioBuffer<float> buffer (2, blockSize);
        for (int start = 0; start < (int) (seconds * sampleRate); start += blockSize)
        {
            juce::MidiBuffer midi;
            if (start == 0)
                midi.addEvent (juce::MidiMessage::noteOn (1, note, 1.0f), 0);
            buffer.clear();
            processor.processBlock (buffer, midi);
            out.insert (out.end(), buffer.getReadPointer (0), buffer.getReadPointer (0) + blockSize);
        }
        juce::MidiBuffer off;
        off.addEvent (juce::MidiMessage::noteOff (1, note), 0);
        buffer.clear();
        processor.processBlock (buffer, off);
        for (int k = 0; k < 40; ++k)
        {
            juce::MidiBuffer none;
            buffer.clear();
            processor.processBlock (buffer, none);
        }
        return out;
    }

    int waveOf (ParagonX1AudioProcessor& processor, int osc)
    {
        return juce::roundToInt (processor.getParameters().getRawParameterValue (ParamIDs::osc (osc, "Wave"))->load());
    }
}

TEST_CASE ("SFZ in the plugin: an oscillator loads it in the background and plays it", "[sfz][plugin]")
{
    Folder f;
    const auto presets = f.dir.getChildFile ("presets");
    presets.createDirectory();
    const auto library = f.dir.getChildFile ("My Piano");
    writeSine (library.getChildFile ("c4.wav"), hzOf (60), 2.0);
    const auto file = writeSfz (library, "<region> sample=c4.wav lokey=36 hikey=84 pitch_keycenter=60\n", "piano.sfz");

    auto processor = makeSfzProcessor (presets);
    processor->loadSfz (0, file);
    CHECK (waveOf (*processor, 0) == (int) synth::OscWave::sfz);
    REQUIRE (processor->waitForSfz());
    CHECK (processor->getSfzState (0) == ParagonX1AudioProcessor::SfzState::loaded);
    CHECK (processor->getSfzName (0) == "piano");
    const auto out = playNote (*processor, 67, 1.0);
    CHECK_THAT (frequency (out, 9600, out.size()), WithinAbs (hzOf (67), 0.3));
    CHECK (processor->getSfzUnderruns() == 0);
    CHECK (processor->getSfzStreams() == 0);   // its stream freed once the note ended

    // The preset names the file, never its samples; another instance loads it from the preset.
    const auto rig = processor->captureRig();
    REQUIRE (rig.sfz.count (0) == 1);
    const auto xml = rig.toXml();
    CHECK (! xml->toString().contains ("RIFF"));
    const auto parsed = Rig::fromXml (*xml);
    REQUIRE (parsed.has_value());
    const auto reread = *parsed;
    CHECK (reread.sfz == rig.sfz);
    auto other = makeSfzProcessor (presets);
    RigLibrary::Entry entry;
    entry.rig = reread;
    other->loadRig (entry);
    REQUIRE (other->waitForSfz());
    CHECK (other->getSfzState (0) == ParagonX1AudioProcessor::SfzState::loaded);
    const auto again = playNote (*other, 67, 0.6);
    CHECK_THAT (frequency (again, 9600, again.size()), WithinAbs (hzOf (67), 0.3));

    // The project too.
    juce::MemoryBlock project;
    processor->getStateInformation (project);
    auto third = makeSfzProcessor (presets);
    third->setStateInformation (project.getData(), (int) project.getSize());
    REQUIRE (third->waitForSfz());
    CHECK (third->getSfzRef (0) == processor->getSfzRef (0));
    CHECK (third->getSfzState (0) == ParagonX1AudioProcessor::SfzState::loaded);

    // Undo takes the load back; REMOVE leaves nothing.
    processor->flushUndoStep();
    processor->undo();
    CHECK (processor->getSfzRef (0).isEmpty());
    CHECK (processor->getSfzInstrument (0) == nullptr);
    processor->redo();
    REQUIRE (processor->waitForSfz());
    CHECK (processor->getSfzState (0) == ParagonX1AudioProcessor::SfzState::loaded);
    processor->clearSfz (0);
    CHECK (processor->getSfzState (0) == ParagonX1AudioProcessor::SfzState::none);
    CHECK (processor->getSfzInstrument (0) == nullptr);
    CHECK (processor->captureRig().sfz.empty());
}

TEST_CASE ("SFZ in the plugin: a held looped note keeps its samples after the preset changes (0.82.1)", "[sfz][plugin]")
{
    // Windows crashed on Sanctuary Organ, whose choir loops: a preset change retired the old instrument and freed it
    // 2 s after its longest sample, while a held looped note still read it. Now it's kept until nothing reads it.
    Folder f;
    const auto presets = f.dir.getChildFile ("presets");
    presets.createDirectory();
    const auto library = f.dir.getChildFile ("Loops");
    writeSine (library.getChildFile ("tone.wav"), 480.0, 0.25);
    const auto looped = writeSfz (library, "<region> sample=tone.wav lokey=36 hikey=84 pitch_keycenter=60 loop_mode=loop_continuous\n", "looped.sfz");
    const auto other = writeSfz (library, "<region> sample=tone.wav lokey=36 hikey=84 pitch_keycenter=72\n", "other.sfz");

    auto processor = makeSfzProcessor (presets);
    processor->loadSfz (0, looped);
    REQUIRE (processor->waitForSfz());
    juce::AudioBuffer<float> buffer (2, blockSize);
    const auto run = [&] (double seconds, juce::MidiBuffer first)
    {
        double power = 0.0;
        int count = 0;
        for (int start = 0; start < (int) (seconds * sampleRate); start += blockSize)
        {
            buffer.clear();
            processor->processBlock (buffer, first);
            first.clear();
            for (int i = 0; i < blockSize; ++i, ++count)
                power += (double) buffer.getSample (0, i) * buffer.getSample (0, i);
        }
        return std::sqrt (power / juce::jmax (1, count));
    };
    juce::MidiBuffer on;
    on.addEvent (juce::MidiMessage::noteOn (1, 60, 1.0f), 0);
    CHECK (run (0.5, on) > 0.05);   // looping past its 0.25 s recording

    // Another instrument on the oscillator while the note is held: the old one is retired, not freed.
    processor->loadSfz (0, other);
    REQUIRE (processor->waitForSfz());
    CHECK (processor->getRetiredSfzCountForTest() == 1);
    juce::Thread::sleep (2600);   // past the old rule's 0.25 s + 2 s
    run (0.1, {});
    processor->runTimerForTest();
    CHECK (processor->getRetiredSfzCountForTest() == 1);   // still read by the held note
    CHECK (run (0.5, {}) > 0.05);                          // ...which still plays its loop

    // Let go: once the note has ended and a block has seen nothing reading it, it's freed.
    juce::MidiBuffer off;
    off.addEvent (juce::MidiMessage::noteOff (1, 60), 0);
    run (3.0, off);
    processor->runTimerForTest();
    CHECK (processor->getRetiredSfzCountForTest() == 0);
}

TEST_CASE ("SFZ in the plugin: a moved library is found by its folder's name; a missing one says so", "[sfz][plugin]")
{
    Folder f;
    const auto presets = f.dir.getChildFile ("presets");
    presets.createDirectory();
    const auto first = f.dir.getChildFile ("drive1/Grand");
    writeSine (first.getChildFile ("c4.wav"), hzOf (60), 0.2);
    const auto file = writeSfz (first, "<region> sample=c4.wav pitch_keycenter=60\n", "grand.sfz");

    auto processor = makeSfzProcessor (presets);
    processor->loadSfz (0, file);
    REQUIRE (processor->waitForSfz());
    const auto ref = processor->getSfzRef (0);
    CHECK (ref.startsWith ("{sfz:Grand}/grand.sfz"));

    // Moved to another drive and loaded from there once (any instrument in it): the old preset finds it.
    const auto moved = f.dir.getChildFile ("drive2/Grand");
    moved.getParentDirectory().createDirectory();
    REQUIRE (first.moveFileTo (moved));
    CHECK (processor->resolveSfz (ref) == juce::File());   // not yet: that folder isn't known
    processor->loadSfz (1, moved.getChildFile ("grand.sfz"));
    REQUIRE (processor->waitForSfz());
    CHECK (processor->resolveSfz (ref) == moved.getChildFile ("grand.sfz"));

    // A preset naming a library this computer doesn't have: NOT LOADED, with what's missing, and silence.
    Rig rig;
    rig.parameters[ParamIDs::osc (0, "Wave")] = (float) synth::OscWave::sfz;
    rig.sfz[0] = "{sfz:Nowhere}/missing.sfz|/no/such/missing.sfz";
    auto lost = makeSfzProcessor (presets);
    RigLibrary::Entry entry;
    entry.rig = rig;
    lost->loadRig (entry);
    lost->waitForSfz();
    CHECK (lost->getSfzState (0) == ParagonX1AudioProcessor::SfzState::failed);
    CHECK (lost->getSfzProblem (0).contains ("missing"));
    const auto out = playNote (*lost, 60, 0.2);
    CHECK (std::all_of (out.begin(), out.end(), [] (float v) { return v == 0.0f; }));
}

//==============================================================================
// Clips of a real SFZ library for the owner (not run by default): PARAGON_SFZ_FILE the .sfz, PARAGON_RENDER the folder.
// Plays it plainly (no filter, the AMP as a piano's: instant attack, sustain held, a 1 s release), the last clip through
// the synth's FILTER and REVERB. Reports the load time, the memory the heads take, the CPU and late disk reads.
TEST_CASE ("Render SFZ clips", "[.sfzrender]")
{
    const juce::File sfzFile (juce::SystemStats::getEnvironmentVariable ("PARAGON_SFZ_FILE", {}));
    REQUIRE (sfzFile.existsAsFile());
    const auto folder = juce::File (juce::SystemStats::getEnvironmentVariable ("PARAGON_RENDER", "/tmp/paragon-render"));
    folder.createDirectory();
    Folder presets;

    auto processor = makeSfzProcessor (presets.dir);
    const auto setParam = [&] (const juce::String& id, float value)
    {
        auto* p = processor->getParameters().getParameter (id);
        REQUIRE (p != nullptr);
        p->setValueNotifyingHost (p->convertTo0to1 (value));
    };
    const auto loadStart = juce::Time::getMillisecondCounterHiRes();
    processor->loadSfz (0, sfzFile);
    REQUIRE (processor->waitForSfz (120000));
    const auto loadSeconds = (juce::Time::getMillisecondCounterHiRes() - loadStart) / 1000.0;
    const auto instrument = processor->getSfzInstrument (0);
    INFO (processor->getSfzProblem (0));
    REQUIRE (instrument != nullptr);
    size_t headBytes = 0;
    for (const auto& s : instrument->samples)
        headBytes += (s->head[0].size() + s->head[1].size()) * sizeof (float);
    WARN (instrument->name << ": " << instrument->regions.size() << " regions, " << instrument->samples.size() << " samples, loaded in "
          << juce::String (loadSeconds, 1) << " s, heads " << juce::String ((double) headBytes / 1.0e6, 0) << " MB; "
          << instrument->problems.joinIntoString ("; "));

    setParam (ParamIDs::osc (0, "Filter"), 0.0f);
    setParam (ParamIDs::ampVel, 0.0f);
    setParam ("amp1Attack", 0.0f);
    setParam ("amp1Sustain", 1.0f);
    setParam ("amp1Release", 1000.0f);
    setParam (ParamIDs::ampReleaseCurve, -1.0f);
    setParam ("voices", 64.0f);
    processor->seedRandomForTest (1);

    struct Event { double beat; int type; int note; float velocity; };   // type 0 on, 1 off, 2 pedal (velocity 0 / 1)
    const auto render = [&] (const juce::String& name, std::vector<Event> events, double bpm, double tailSeconds, bool paced)
    {
        std::stable_sort (events.begin(), events.end(), [] (const Event& a, const Event& b) { return a.beat < b.beat; });
        const auto secondsPerBeat = 60.0 / bpm;
        const auto total = (int) ((events.back().beat * secondsPerBeat + tailSeconds) * sampleRate);
        processor->setNonRealtime (! paced);
        const auto underrunsBefore = processor->getSfzUnderruns();
        juce::AudioBuffer<float> out (2, total + blockSize), block (2, blockSize);
        size_t next = 0;
        double busy = 0.0;
        const auto start = juce::Time::getMillisecondCounterHiRes();
        for (int at = 0; at < total; at += blockSize)
        {
            juce::MidiBuffer midi;
            while (next < events.size() && (int) (events[next].beat * secondsPerBeat * sampleRate) < at + blockSize)
            {
                const auto& e = events[next++];
                const auto offset = juce::jlimit (0, blockSize - 1, (int) (e.beat * secondsPerBeat * sampleRate) - at);
                midi.addEvent (e.type == 0 ? juce::MidiMessage::noteOn (1, e.note, e.velocity)
                             : e.type == 1 ? juce::MidiMessage::noteOff (1, e.note)
                                           : juce::MidiMessage::controllerEvent (1, 64, e.velocity > 0.5f ? 127 : 0), offset);
            }
            block.clear();
            const auto t0 = juce::Time::getMillisecondCounterHiRes();
            processor->processBlock (block, midi);
            busy += juce::Time::getMillisecondCounterHiRes() - t0;
            for (int c = 0; c < 2; ++c)
                out.copyFrom (c, at, block, c, 0, blockSize);
            if (paced)   // as a DAW plays live: a block every 10.7 ms
                while (juce::Time::getMillisecondCounterHiRes() - start < 1000.0 * (at + blockSize) / sampleRate)
                    juce::Thread::sleep (1);
        }
        out.setSize (2, total, true);
        auto peak = 0.0f;
        for (int c = 0; c < 2; ++c)
            peak = juce::jmax (peak, out.getMagnitude (c, 0, total));
        WARN (name << ": peak " << juce::String (juce::Decibels::gainToDecibels (peak), 1) << " dBFS, CPU "
              << juce::String (100.0 * busy / (1000.0 * total / sampleRate), 1) << "% of a core"
              << (paced ? ", live: " + juce::String (processor->getSfzUnderruns() - underrunsBefore) + " late samples" : juce::String()));
        const auto file = folder.getChildFile (name + ".wav");
        file.deleteFile();
        juce::WavAudioFormat wav;
        std::unique_ptr<juce::OutputStream> stream (file.createOutputStream().release());
        auto writer = wav.createWriterFor (stream, juce::AudioFormatWriterOptions{}.withSampleRate (sampleRate).withNumChannels (2).withBitsPerSample (24));
        REQUIRE (writer != nullptr);
        writer->writeFromAudioSampleBuffer (out, 0, total);
    };
    const auto note = [] (std::vector<Event>& e, double beat, int key, double length, float velocity)
    {
        e.push_back ({ beat, 0, key, velocity });
        e.push_back ({ beat + length, 1, key, 0.0f });
    };
    const auto pedal = [] (std::vector<Event>& e, double down, double up)
    {
        e.push_back ({ down, 2, 64, 1.0f });
        e.push_back ({ up, 2, 64, 0.0f });
    };

    // 1. Velocity: middle C soft to hard, then A from the bottom to the top at a medium touch.
    {
        std::vector<Event> e;
        auto beat = 0.0;
        for (const auto v : { 0.15f, 0.35f, 0.55f, 0.75f, 0.95f })
        {
            note (e, beat, 60, 1.6, v);
            beat += 2.0;
        }
        for (int key = 21; key <= 105; key += 12)
        {
            note (e, beat, key, 1.6, 0.6f);
            beat += 2.0;
        }
        render ("01 Salamander - soft to hard, then low to high", e, 80.0, 3.0, false);
    }
    // 2. Chords with the pedal, changed at each chord (Am F C G), in A minor at 70 BPM.
    const std::vector<std::vector<int>> chords { { 45, 57, 60, 64, 69 }, { 41, 53, 57, 60, 65 }, { 48, 55, 60, 64, 67 }, { 43, 55, 59, 62, 67 } };
    {
        std::vector<Event> e;
        for (int bar = 0; bar < 8; ++bar)
        {
            const auto& chord = chords[(size_t) bar % 4];
            const auto at = bar * 4.0;
            pedal (e, at + 0.1, at + 3.95);
            for (size_t k = 0; k < chord.size(); ++k)
                note (e, at + 0.03 * (double) k, chord[k], k == 0 ? 3.8 : 1.0, k == 0 ? 0.62f : 0.48f);
            note (e, at + 2.0, chord[2] + 12, 1.5, 0.4f);
        }
        render ("02 Salamander - chords with the pedal", e, 70.0, 4.0, false);
    }
    // 3. A melody over a left hand, played live (paced like a DAW, the disk read as it plays: late reads are counted).
    {
        std::vector<Event> e;
        const int melody[] = { 76, 74, 72, 71, 72, 74, 76, 79, 77, 76, 74, 72, 74, 71, 69, 69 };
        const float touch[] = { 0.6f, 0.45f, 0.5f, 0.4f, 0.5f, 0.55f, 0.65f, 0.8f, 0.6f, 0.5f, 0.45f, 0.5f, 0.55f, 0.45f, 0.5f, 0.35f };
        for (int k = 0; k < 16; ++k)
            note (e, k * 1.0, melody[k], k % 4 == 3 ? 1.9 : 0.9, touch[k]);
        for (int bar = 0; bar < 4; ++bar)
        {
            const auto& chord = chords[(size_t) bar];
            pedal (e, bar * 4.0 + 0.05, bar * 4.0 + 3.9);
            for (int k = 0; k < 4; ++k)
                note (e, bar * 4.0 + k, k % 2 == 0 ? chord[0] : chord[1], 0.9, 0.42f);
        }
        render ("03 Salamander - melody, played live", e, 76.0, 4.0, true);
    }
    // 5 (before the filter goes on). A chord held 20 s: a looped sustain holds it; one that isn't ends with its recording.
    {
        std::vector<Event> e;
        for (const auto key : { 48, 55, 60, 64 })
            note (e, 0.0, key, 23.0, 0.7f);   // 23 beats at 70 BPM: about 20 s
        render ("05 a chord held 20 seconds", e, 70.0, 3.0, false);
    }
    // 4. The same chords through the synth: a low-pass opening over each chord (the FILTER's envelope) and the REVERB.
    {
        setParam (ParamIDs::osc (0, "Filter"), 1.0f);
        setParam ("flt1On", 1.0f);
        setParam ("flt1Cutoff", 500.0f);
        setParam ("flt1Env", 0.6f);
        setParam ("flt1Attack", 1200.0f);
        setParam ("flt1Decay", 2500.0f);
        setParam ("flt1Sustain", 0.3f);
        setParam ("reverbOn", 1.0f);
        setParam ("reverbMix", 0.35f);
        std::vector<Event> e;
        for (int bar = 0; bar < 4; ++bar)
        {
            const auto& chord = chords[(size_t) bar];
            pedal (e, bar * 4.0 + 0.1, bar * 4.0 + 3.95);
            for (size_t k = 0; k < chord.size(); ++k)
                note (e, bar * 4.0 + 0.03 * (double) k, chord[k], 3.8, 0.55f);
        }
        render ("04 Salamander - through the filter and reverb", e, 70.0, 5.0, false);
    }
}

//==============================================================================
// 0.75.0: THE MOD WHEEL, FILTERS and KEY SWITCHES, as orchestral libraries' "performance" patches use them.
namespace
{
    juce::MidiMessage wheelAt (int value) { return juce::MidiMessage::controllerEvent (1, 1, value); }
}

TEST_CASE ("SFZ: the mod wheel crossfades layers (XFIN / XFOUT_LOCC1) live while the note holds, without a click", "[sfz]")
{
    // A soft layer at 480 Hz fading out from the wheel at 0 to 64, a loud one at 720 Hz fading in across the same
    // (XF_CCCURVE=gain, as the orchestra library sets it).
    Folder f;
    writeSine (f.dir.getChildFile ("soft.wav"), 480.0, 2.0);
    writeSine (f.dir.getChildFile ("loud.wav"), 720.0, 2.0);
    const auto inst = synth::sfz::load (writeSfz (f.dir,
        "<group> key=60 amp_veltrack=0 xf_cccurve=gain\n"
        "<region> sample=soft.wav xfout_locc1=0 xfout_hicc1=64\n"
        "<region> sample=loud.wav xfin_locc1=0 xfin_hicc1=64\n"));
    REQUIRE (inst != nullptr);
    CHECK (inst->wheelDynamics);
    CHECK (! inst->problems.joinIntoString (";").contains ("xfin_locc1"));
    const auto levels = [&] (int wheel)
    {
        SfzPlayer p (inst.get());
        p.midi (wheelAt (wheel));
        p.render (0.01);
        p.on (60);
        const auto out = p.render (0.3);
        return std::make_pair (levelAt (out[0], 480.0, 960, 9600) / 0.5, levelAt (out[0], 720.0, 960, 9600) / 0.5);
    };
    auto [soft, loud] = levels (0);
    CHECK_THAT (soft, WithinAbs (1.0, 0.01));
    CHECK (loud < 0.001);
    std::tie (soft, loud) = levels (127);
    CHECK (soft < 0.001);
    CHECK_THAT (loud, WithinAbs (1.0, 0.01));
    std::tie (soft, loud) = levels (32);   // halfway through the fade: each at half (straight, XF_CCCURVE=gain)
    CHECK_THAT (soft, WithinAbs (0.5, 0.01));
    CHECK_THAT (loud, WithinAbs (0.5, 0.01));

    // Live: the note starts soft; moving the wheel up while it holds brings the loud layer in (both were started).
    SfzPlayer p (inst.get());
    p.midi (wheelAt (0));
    p.render (0.01);
    p.on (60);
    const auto before = p.render (0.3);
    p.midi (wheelAt (127));
    const auto after = p.render (0.3);
    CHECK (levelAt (before[0], 720.0, 960, 9600) < 0.001);
    CHECK_THAT (levelAt (after[0], 720.0, 2400, 9600) / 0.5, WithinAbs (1.0, 0.01));
    CHECK (levelAt (after[0], 480.0, 2400, 9600) < 0.001);
    // No step: the change glides across a block, so no sample jumps further than the two sines can move.
    auto biggest = 0.0f;
    for (size_t i = 1; i < 2048; ++i)
        biggest = juce::jmax (biggest, std::abs (after[0][i] - after[0][i - 1]));
    const auto sineStep = 0.5f * (float) (juce::MathConstants<double>::twoPi * 720.0 / sampleRate);
    CHECK (biggest < 1.2f * sineStep);
}

TEST_CASE ("SFZ: GAIN_CC1 raises the level with the wheel; SET_CC1 stands for the wheel until it's moved", "[sfz]")
{
    Folder f;
    writeSine (f.dir.getChildFile ("tone.wav"), 480.0, 1.0);
    const auto inst = synth::sfz::load (writeSfz (f.dir,
        "<control> set_cc1=127\n"
        "<region> sample=tone.wav key=60 amp_veltrack=0 volume=-12 gain_cc1=12\n"));
    REQUIRE (inst != nullptr);
    CHECK (inst->setCc1 == 127);
    const auto levelWith = [&] (int wheel)
    {
        SfzPlayer p (inst.get());
        if (wheel >= 0)
        {
            p.midi (wheelAt (wheel));
            p.render (0.01);
        }
        p.on (60);
        const auto out = p.render (0.3);
        return db (levelAt (out[0], 480.0, 960, 9600) / 0.5);
    };
    CHECK_THAT (levelWith (0), WithinAbs (-12.0, 0.05));
    CHECK_THAT (levelWith (127), WithinAbs (0.0, 0.05));
    CHECK_THAT (levelWith (64), WithinAbs (-12.0 + 12.0 * 64.0 / 127.0, 0.05));   // dB in proportion
    CHECK_THAT (levelWith (-1), WithinAbs (0.0, 0.05));   // untouched: SET_CC1 (127)
}

TEST_CASE ("SFZ: FIL_TYPE low- and high-pass at CUTOFF, moved by FIL_VELTRACK, FIL_KEYTRACK and CUTOFF_CC1", "[sfz]")
{
    Folder f;
    writeSine (f.dir.getChildFile ("hi.wav"), 4000.0, 1.0);
    writeSine (f.dir.getChildFile ("lo.wav"), 250.0, 1.0);
    const auto cut = [&] (const juce::String& sample, double hz, const juce::String& filter, float velocity = 1.0f, int wheel = 0, int key = 60)
    {
        const auto inst = synth::sfz::load (writeSfz (f.dir,
            "<region> sample=" + sample + " lokey=0 hikey=127 pitch_keycenter=" + juce::String (key) + " amp_veltrack=0 " + filter + "\n",
            "f" + juce::String (juce::Random::getSystemRandom().nextInt (1000000)) + ".sfz"));
        REQUIRE (inst != nullptr);
        SfzPlayer p (inst.get());
        p.midi (wheelAt (wheel));
        p.render (0.01);
        p.on (key, velocity);
        const auto out = p.render (0.4);
        return db (levelAt (out[0], hz, 4800, 9600) / 0.5);
    };
    // Two octaves above a 1 kHz cutoff: a one-pole falls about 12 dB, a two-pole (Butterworth) about 24.
    CHECK_THAT (cut ("hi.wav", 4000.0, "fil_type=lpf_1p cutoff=1000"), WithinAbs (-12.3, 0.6));
    CHECK_THAT (cut ("hi.wav", 4000.0, "fil_type=lpf_2p cutoff=1000"), WithinAbs (-24.1, 0.6));
    CHECK_THAT (cut ("hi.wav", 4000.0, "cutoff=1000"), WithinAbs (-24.1, 0.6));   // lpf_2p is the default
    // Two octaves below: the high-passes.
    CHECK_THAT (cut ("lo.wav", 250.0, "fil_type=hpf_1p cutoff=1000"), WithinAbs (-12.3, 0.6));
    CHECK_THAT (cut ("lo.wav", 250.0, "fil_type=hpf_2p cutoff=1000"), WithinAbs (-24.1, 0.6));
    // At the cutoff a Butterworth two-pole is 3 dB down; RESONANCE 6 dB lifts it to +3.
    CHECK_THAT (cut ("hi.wav", 4000.0, "cutoff=4000"), WithinAbs (-3.0, 0.2));
    CHECK_THAT (cut ("hi.wav", 4000.0, "cutoff=4000 resonance=6"), WithinAbs (3.0, 0.2));
    // FIL_VELTRACK 2400 cents (two octaves) from 1 kHz: full velocity opens it to 4 kHz (-3 dB), half to 2 kHz.
    CHECK_THAT (cut ("hi.wav", 4000.0, "cutoff=1000 fil_veltrack=2400"), WithinAbs (-3.0, 0.2));
    CHECK (cut ("hi.wav", 4000.0, "cutoff=1000 fil_veltrack=2400", 0.5f) < -10.0);
    // CUTOFF_CC1: the wheel at the top opens it two octaves; at the bottom it's as set.
    CHECK_THAT (cut ("hi.wav", 4000.0, "cutoff=1000 cutoff_cc1=2400", 1.0f, 127), WithinAbs (-3.0, 0.2));
    CHECK_THAT (cut ("hi.wav", 4000.0, "cutoff=1000 cutoff_cc1=2400", 1.0f, 0), WithinAbs (-24.1, 0.6));
    // FIL_KEYTRACK 100: a key two octaves above FIL_KEYCENTER moves the cutoff up two octaves with it.
    CHECK_THAT (cut ("hi.wav", 4000.0, "cutoff=1000 fil_keytrack=100 fil_keycenter=36", 1.0f, 0, 60), WithinAbs (-3.0, 0.2));
    // No CUTOFF: no filter at all.
    CHECK_THAT (cut ("hi.wav", 4000.0, "fil_type=lpf_2p"), WithinAbs (0.0, 0.05));
}

TEST_CASE ("SFZ: key switches (SW_LOKEY / SW_HIKEY / SW_LAST / SW_DEFAULT / SW_LABEL) pick the regions, and play nothing", "[sfz]")
{
    // Two playing styles of one key: SUSTAIN (480 Hz) on C1, STACCATO (720 Hz) on D1, as the orchestra's KS patches
    // put them (a <global> per style round an #include).
    Folder f;
    writeSine (f.dir.getChildFile ("sus.wav"), 480.0, 1.0);
    writeSine (f.dir.getChildFile ("stac.wav"), 720.0, 1.0);
    f.dir.getChildFile ("sus.sfz").replaceWithText ("<control> set_cc1=96\n<group> amp_veltrack=0\n<region> sample=sus.wav lokey=50 hikey=70 pitch_keycenter=60\n");
    f.dir.getChildFile ("stac.sfz").replaceWithText ("<group> amp_veltrack=0\n<region> sample=stac.wav lokey=50 hikey=70 pitch_keycenter=60\n");
    const auto inst = synth::sfz::load (writeSfz (f.dir,
        "<global> sw_default=c1 sw_lokey=c1 sw_hikey=d1 sw_last=c1 sw_label=Sustain\n#include \"sus.sfz\"\n"
        "<global> sw_default=c1 sw_lokey=c1 sw_hikey=d1 sw_last=d1 sw_label=Staccato\n#include \"stac.sfz\"\n", "ks.sfz"));
    REQUIRE (inst != nullptr);
    CHECK (inst->switchLo == 24);
    CHECK (inst->switchHi == 26);
    CHECK (inst->switchDefault == 24);
    CHECK (inst->switchLabel (24) == "Sustain");
    CHECK (inst->switchLabel (26) == "Staccato");
    CHECK (inst->isSwitch (26));
    CHECK (! inst->isSwitch (60));
    CHECK (inst->setCc1 == 96);   // <control> from the included file

    SfzPlayer p (inst.get());
    // A plain saw on oscillator 2 too: a switch key must not play it either.
    p.osc (1).on = true;
    p.osc (1).wave = synth::OscWave::saw;
    p.osc (1).volume = 0.0f;   // (silent here; switched on below)
    const auto toneOf = [&] (int note)
    {
        p.on (note);
        const auto out = p.render (0.3);
        p.off (note);
        p.render (0.3);
        return std::make_pair (levelAt (out[0], 480.0, 960, 9600) / 0.5, levelAt (out[0], 720.0, 960, 9600) / 0.5);
    };
    auto [sus, stac] = toneOf (60);   // SW_DEFAULT: Sustain
    CHECK_THAT (sus, WithinAbs (1.0, 0.02));
    CHECK (stac < 0.001);
    CHECK (p.engine.getSfzSwitch (0) == 24);
    p.osc (1).volume = 1.0f;
    p.on (26);   // D1: the switch to Staccato. Nothing sounds, the saw neither.
    const auto pressed = p.render (0.2);
    p.off (26);
    p.render (0.1);
    CHECK (rms (pressed[0], 0, pressed[0].size()) < 1.0e-6);
    CHECK (p.engine.getSfzSwitch (0) == 26);
    p.osc (1).volume = 0.0f;
    std::tie (sus, stac) = toneOf (60);
    CHECK (sus < 0.001);
    CHECK_THAT (stac, WithinAbs (1.0, 0.02));
}

TEST_CASE ("SFZ: DEFAULT_PATH changed between groups applies to the regions after it (1.78.0)", "[sfz]")
{
    // As VSCO 2's keyswitch files: each playing style's samples in a folder of its own, a <control> before each.
    Folder f;
    f.dir.getChildFile ("sus").createDirectory();
    f.dir.getChildFile ("pizz").createDirectory();
    writeSine (f.dir.getChildFile ("sus").getChildFile ("a.wav"), 480.0, 1.0);
    writeSine (f.dir.getChildFile ("pizz").getChildFile ("a.wav"), 720.0, 1.0);
    const auto inst = synth::sfz::load (writeSfz (f.dir,
        "<control> default_path=sus\\\n<group> sw_lokey=c1 sw_hikey=d1 sw_default=c1 sw_last=c1 sw_label=Sustain amp_veltrack=0\n"
        "<region> sample=a.wav lokey=50 hikey=70 pitch_keycenter=60\n"
        "<control> default_path=pizz\\\n<group> sw_lokey=c1 sw_hikey=d1 sw_last=d1 sw_label=Pizzicato amp_veltrack=0\n"
        "<region> sample=a.wav lokey=50 hikey=70 pitch_keycenter=60\n", "ks.sfz"));
    REQUIRE (inst != nullptr);
    REQUIRE (inst->samples.size() == 2);   // two files, not one read twice from the last folder
    CHECK (inst->samples[0]->file.getParentDirectory().getFileName() == "sus");
    CHECK (inst->samples[1]->file.getParentDirectory().getFileName() == "pizz");
    CHECK (inst->switchLabel (24) == "Sustain");
    CHECK (inst->switchLabel (26) == "Pizzicato");
}

TEST_CASE ("SFZ: a SECTION plays each part on its own keys, their articulations on shared switch keys (1.78.0)", "[sfz]")
{
    // Two parts, as PR7-O's sections: a low one (keys 40-59) with SUSTAIN and STACCATO, a high one (60-80) with ARCO (a
    // sustain) and PIZZICATO, each with its own switch keys (which would sit inside the other's keys in a real section).
    Folder f;
    writeSine (f.dir.getChildFile ("lowSus.wav"), 300.0, 1.0);
    writeSine (f.dir.getChildFile ("lowStac.wav"), 450.0, 1.0);
    writeSine (f.dir.getChildFile ("highArco.wav"), 600.0, 1.0);
    writeSine (f.dir.getChildFile ("highPizz.wav"), 900.0, 1.0);
    const auto low = writeSfz (f.dir,
        "<global> sw_default=c1 sw_lokey=c1 sw_hikey=d1 amp_veltrack=0 pitch_keytrack=0\n"
        "<group> sw_last=c1 sw_label=Sustain\n<region> sample=lowSus.wav lokey=30 hikey=90 pitch_keycenter=60\n"
        "<group> sw_last=d1 sw_label=Staccato\n<region> sample=lowStac.wav lokey=30 hikey=90 pitch_keycenter=60\n", "low.sfz");
    const auto high = writeSfz (f.dir,
        "<global> sw_default=c0 sw_lokey=c0 sw_hikey=d0 amp_veltrack=0 pitch_keytrack=0\n"
        "<group> sw_last=c0 sw_label=C0 Arco\n<region> sample=highArco.wav lokey=30 hikey=100 pitch_keycenter=60\n"
        "<group> sw_last=d0 sw_label=D0 Pizzicato\n<region> sample=highPizz.wav lokey=30 hikey=100 pitch_keycenter=60\n", "high.sfz");
    const auto inst = synth::sfz::loadSection ({ { low, 40, 59 }, { high, 60, 80 } });
    REQUIRE (inst != nullptr);
    // The kinds in the usual order (sustain, staccato, pizzicato) from the first C over the top key (80): C6 = 84.
    CHECK (inst->switchLo == 84);
    CHECK (inst->switchHi == 86);
    CHECK (inst->switchDefault == 84);
    CHECK (inst->switchLabel (84) == "Sustain");
    CHECK (inst->switchLabel (85) == "Staccato");
    CHECK (inst->switchLabel (86) == "Pizzicato");
    CHECK (inst->loKey == 40);
    CHECK (inst->hiKey == 80);
    CHECK (synth::sfz::articulationKind ("C#2 Tremolo") == "tremolo");
    CHECK (synth::sfz::articulationKind ("Sus NV") == "sustain non-vibrato");

    SfzPlayer p (inst.get());
    const auto play = [&] (int note, double hz)
    {
        p.on (note);
        const auto out = p.render (0.3);
        p.off (note);
        p.render (0.3);
        return levelAt (out[0], hz, 960, 9600) / 0.5;
    };
    // Sustain (the default): the low part's sustain on its keys, the high part's arco (its sustain) on its own.
    CHECK_THAT (play (50, 300.0), WithinAbs (1.0, 0.02));
    CHECK_THAT (play (70, 600.0), WithinAbs (1.0, 0.02));
    CHECK (play (70, 300.0) < 0.001);   // (the low part's samples cover 70 in its file, but not in the section)
    CHECK (play (35, 300.0) < 0.001);   // under the section
    // STACCATO: the low part's; the high part has none and is silent under it.
    p.on (85);
    p.render (0.05);
    p.off (85);
    CHECK_THAT (play (50, 450.0), WithinAbs (1.0, 0.02));
    CHECK (play (70, 600.0) < 0.001);
    CHECK (play (70, 900.0) < 0.001);
    // PIZZICATO: the high part's; the low part is silent.
    p.on (86);
    p.render (0.05);
    p.off (86);
    CHECK_THAT (play (70, 900.0), WithinAbs (1.0, 0.02));
    CHECK (play (50, 300.0) < 0.001);
    CHECK (play (50, 450.0) < 0.001);
}

TEST_CASE ("SFZ: a SECTION's reference round-trips and names its library (1.78.0)", "[sfz]")
{
    const auto ref = libraries::sectionRef ({ { libraries::refFor (libraries::vsco(), "CelloEns-KS.sfz"), 36, 47 },
                                              { libraries::refFor (libraries::vsco(), "ViolinEns-KS.sfz"), 55, 86 } });
    CHECK (libraries::isSectionRef (ref));
    CHECK (! libraries::isSectionRef (libraries::refFor (libraries::vsco())));
    const auto parts = libraries::sectionParts (ref);
    REQUIRE (parts.size() == 2);
    CHECK (parts[0].ref == libraries::refFor (libraries::vsco(), "CelloEns-KS.sfz"));
    CHECK (parts[0].low == 36);
    CHECK (parts[1].high == 86);
    CHECK (libraries::libraryFor (ref) == &libraries::vsco());
}

// The real orchestra (0.75.0): PARAGON_SSO=<the library's "Sonatina Symphonic Orchestra" folder>. Its performance
// patches with the wheel low, middling and high: the level and the brightness (the share of power above 2 kHz).
TEST_CASE ("SFZ: the orchestra's performance patches follow the wheel (report)", "[.ssocheck]")
{
    const juce::File folder (juce::SystemStats::getEnvironmentVariable ("PARAGON_SSO", {}));
    REQUIRE (folder.isDirectory());
    for (const auto* name : { "Strings - Performance/1st Violins Sustain.sfz", "Brass - Performance/Trumpets Sustain.sfz",
                              "Brass - Performance/Horns KS.sfz", "Woodwinds - Performance/Alto Flute Solo Sustain (looped).sfz",
                              "Strings - Performance/All Strings KS.sfz", "Brass - Notation/Trumpets Sustain (looped).sfz",
                              "Concert Harp.sfz" })
    {
        const auto inst = synth::sfz::load (folder.getChildFile (name));
        REQUIRE (inst != nullptr);
        juce::String line = juce::String (name) + ": " + juce::String ((int) inst->regions.size()) + " regions, problems: "
                          + inst->problems.joinIntoString ("; ");
        if (! inst->switchLabels.empty())
        {
            line << "\n   switches:";
            for (const auto& [k, label] : inst->switchLabels)
                line << " " << juce::MidiMessage::getMidiNoteName (k, true, true, 4) << "=" << label;
        }
        for (const auto wheel : { 20, 64, 127 })
        {
            SfzPlayer p (inst.get());
            p.midi (wheelAt (wheel));
            p.render (0.01);
            p.on (inst->isSwitch (60) ? 72 : 60, 0.8f);
            auto out = p.render (1.5);
            const auto level = db (rms (out[0], 24000, out[0].size()));
            // Brightness: the power left after a 2 kHz high-pass (two one-poles), against the whole.
            double hp = 0.0, total = 0.0, z1 = 0.0, z2 = 0.0, x1 = 0.0, y1 = 0.0;
            const auto a = std::exp (-juce::MathConstants<double>::twoPi * 2000.0 / sampleRate);
            for (size_t i = 24000; i < out[0].size(); ++i)
            {
                const auto x = (double) out[0][i];
                const auto lp1 = (1.0 - a) * x + a * z1; z1 = lp1;
                const auto h1 = x - lp1;
                const auto lp2 = (1.0 - a) * h1 + a * z2; z2 = lp2;
                const auto h2 = h1 - lp2;
                hp += h2 * h2;
                total += x * x;
                juce::ignoreUnused (x1, y1);
            }
            line << "\n   wheel " << wheel << ": " << juce::String (level, 1) << " dB, above 2 kHz " << juce::String (100.0 * hp / juce::jmax (1e-12, total), 1) << "%";
        }
        WARN (line);
    }
}

// Demo clips (0.75.0): PARAGON_SSO=<the library's folder>, PARAGON_RENDER=<where to write>. Dry (no reverb), as the
// engine plays them: the strings swelling and falling with the wheel, the horns through their key-switched styles,
// a trumpet soft then loud.
TEST_CASE ("SFZ: dynamics and key switch demo clips (render)", "[.dynamicsdemo]")
{
    const juce::File folder (juce::SystemStats::getEnvironmentVariable ("PARAGON_SSO", {}));
    const juce::File out (juce::SystemStats::getEnvironmentVariable ("PARAGON_RENDER", {}));
    REQUIRE (folder.isDirectory());
    out.createDirectory();
    const auto write = [&] (const juce::String& name, const std::vector<float>& l, const std::vector<float>& r, float gain = 1.0f)
    {
        juce::AudioBuffer<float> buffer (2, (int) l.size());
        buffer.copyFrom (0, 0, l.data(), (int) l.size(), gain);
        buffer.copyFrom (1, 0, r.data(), (int) r.size(), gain);
        const auto file = out.getChildFile (name + ".wav");
        file.deleteFile();
        juce::WavAudioFormat wav;
        std::unique_ptr<juce::OutputStream> stream (file.createOutputStream().release());
        auto writer = wav.createWriterFor (stream, juce::AudioFormatWriterOptions().withSampleRate (sampleRate).withNumChannels (2).withBitsPerSample (24));
        REQUIRE (writer != nullptr);
        writer->writeFromAudioSampleBuffer (buffer, 0, buffer.getNumSamples());
    };
    struct Clip { std::vector<float> l, r; void add (const std::array<std::vector<float>, 2>& a) { l.insert (l.end(), a[0].begin(), a[0].end()); r.insert (r.end(), a[1].begin(), a[1].end()); } };
    const auto setUp = [] (SfzPlayer& p)
    {
        p.settings.amp.envelope.attackMs = 2.0f;
        p.settings.amp.envelope.releaseMs = 700.0f;
        p.settings.play.voices = 32;
    };

    {   // 1. Strings: a held chord, the wheel up over four seconds and back down.
        const auto inst = synth::sfz::load (folder.getChildFile ("Strings - Performance/All Strings KS.sfz"));
        REQUIRE (inst != nullptr);
        SfzPlayer p (inst.get());
        setUp (p);
        Clip c;
        p.midi (wheelAt (8));
        c.add (p.render (0.05));
        for (const auto n : { 50, 53, 57, 62 })
            p.on (n, 0.8f);
        for (int step = 0; step <= 160; ++step)   // 8 s in 50 ms steps: up to the top at 4 s, back down by 8
        {
            const auto t = step / 160.0;
            p.midi (wheelAt (juce::roundToInt (8.0 + 119.0 * std::sin (juce::MathConstants<double>::pi * t))));
            c.add (p.render (0.05));
        }
        for (const auto n : { 50, 53, 57, 62 })
            p.off (n);
        c.add (p.render (2.0));
        write ("1 Strings - the wheel swells and falls", c.l, c.r, 0.22f);   // (four sections at the top: no limiter here)
    }
    {   // 2. Horns: one phrase in each playing style, chosen by its key switch.
        const auto inst = synth::sfz::load (folder.getChildFile ("Brass - Performance/Horns KS.sfz"));
        REQUIRE (inst != nullptr);
        SfzPlayer p (inst.get());
        setUp (p);
        Clip c;
        p.midi (wheelAt (100));
        c.add (p.render (0.05));
        const int phrase[] = { 50, 53, 57, 55, 53, 50 };
        const double lengths[] = { 0.45, 0.45, 0.9, 0.45, 0.45, 1.2 };
        for (const auto style : { 84, 86, 88 })   // C6 SUSTAIN, D6 MARCATO, E6 STACCATO
        {
            p.on (style, 0.8f);
            p.off (style);
            for (size_t k = 0; k < 6; ++k)
            {
                p.on (phrase[k], 0.85f);
                c.add (p.render (lengths[k] * 0.92));
                p.off (phrase[k]);
                c.add (p.render (lengths[k] * 0.08));
            }
            c.add (p.render (0.8));
        }
        c.add (p.render (1.0));
        write ("2 Horns - sustain, marcato, staccato by key switch", c.l, c.r);
    }
    {   // 3. Trumpets: a note soft (wheel low), then loud (wheel high): another recording, brighter, not just louder.
        const auto inst = synth::sfz::load (folder.getChildFile ("Brass - Performance/Trumpets Sustain.sfz"));
        REQUIRE (inst != nullptr);
        SfzPlayer p (inst.get());
        setUp (p);
        Clip c;
        for (const auto wheel : { 25, 70, 120 })
        {
            p.midi (wheelAt (wheel));
            c.add (p.render (0.05));
            p.on (62, 0.8f);
            c.add (p.render (2.2));
            p.off (62);
            c.add (p.render (0.9));
        }
        write ("3 Trumpets - wheel low, middle, high", c.l, c.r, 1.8f);
    }
}

TEST_CASE ("SFZ: the Versilian collection's and Sam's Sonor's instruments load and play (report)", "[.vcslcheck]")
{
    // 0.81.0: PARAGON_LIBRARIES (a folder holding both, under their pinned folder names): every instrument the coming
    // presets might use, its regions, what isn't played, and its level at C4 (or its own keys) soft and hard.
    const juce::File folder (juce::SystemStats::getEnvironmentVariable ("PARAGON_LIBRARIES", {}));
    REQUIRE (folder.isDirectory());
    struct Item { const char* library; const char* sfz; int note; };
    const auto vcsl = "VCSL-dfcf4a4918771eee884b96ad4493de82ef84daf6", sonor = "SamsSonor-ef3e32058924ed1c3335e86d03094d3f310a9104";
    const Item items[] {
        { vcsl, "Aerophones/Edge-blown Aerophones/Pipe Organ - Loud.sfz", 60 },
        { vcsl, "Aerophones/Edge-blown Aerophones/Pipe Organ - Quiet.sfz", 60 },
        { vcsl, "Aerophones/Edge-blown Aerophones/Pipe Organ - Loud Pedal.sfz", 36 },
        { vcsl, "Aerophones/Edge-blown Aerophones/Renaissance Organ - Full.sfz", 60 },
        { vcsl, "Idiophones/Struck Idiophones/Tubular Bells 1.sfz", 60 },
        { vcsl, "Idiophones/Struck Idiophones/Tubular Bells 2.sfz", 60 },
        { vcsl, "Idiophones/Struck Idiophones/Hand Chimes.sfz", 72 },
        { vcsl, "Idiophones/Struck Idiophones/Hand Bells, Nepalese.sfz", 60 },
        { vcsl, "Idiophones/Struck Idiophones/Gong 1.sfz", 60 },
        { vcsl, "Idiophones/Friction Idiophones/Wine Glasses - Slow.sfz", 75 },
        { vcsl, "Membranophones/Struck Membranophones/Snare Drum, Rope Tension.sfz", 62 },
        { vcsl, "Membranophones/Struck Membranophones/Legacy Snares - drum3_marching.sfz", 60 },
        { vcsl, "Membranophones/Struck Membranophones/Timpani 1 - Hit.sfz", 43 },
        { vcsl, "Membranophones/Struck Membranophones/Timpani 1 - Roll.sfz", 43 },
        { vcsl, "Membranophones/Struck Membranophones/Bass Drum 1.sfz", 60 },
        { vcsl, "Aerophones/Free Aerophones/Siren.sfz", 60 },
        // (VCSL's psaltery .sfz files are there but its samples aren't in the release: not used.)
        { sonor, "SamsSonor.sfz", 38 },
        { sonor, "SamsSonor.sfz", 40 },
        { sonor, "SamsSonor.sfz", 36 },
    };
    for (const auto& item : items)
    {
        const auto file = folder.getChildFile (item.library).getChildFile (item.sfz);
        if (! file.existsAsFile())
        {
            WARN ("missing: " << file.getFullPathName());
            continue;
        }
        const auto inst = synth::sfz::load (file);
        if (inst == nullptr)
        {
            WARN ("didn't load: " << item.sfz);
            continue;
        }
        juce::String line = juce::String (item.sfz) + " (key " + juce::String (item.note) + "): " + juce::String ((int) inst->regions.size())
                          + " regions, keys " + juce::String (inst->loKey) + "-" + juce::String (inst->hiKey) + ", problems: "
                          + inst->problems.joinIntoString ("; ");
        if (! inst->switchLabels.empty())
        {
            line << "\n   switches:";
            for (const auto& [k, label] : inst->switchLabels)
                line << " " << k << "=" << label;
        }
        for (const auto velocity : { 0.3f, 0.6f, 1.0f })
        {
            SfzPlayer p (inst.get());
            p.on (item.note, velocity);
            auto out = p.render (2.0);
            float peak = 0.0f;
            for (auto v : out[0])
                peak = juce::jmax (peak, std::abs (v));
            line << "\n   velocity " << velocity << ": rms " << juce::String (db (rms (out[0], 0, out[0].size())), 1) << " dB, peak "
                 << juce::String (juce::Decibels::gainToDecibels (peak), 1) << " dB, still sounding at 1.8 s "
                 << juce::String (db (rms (out[0], (size_t) (1.8 * sampleRate), out[0].size())), 1) << " dB";
        }
        WARN (line);
    }
}

// (0.89.2) How long each library instrument the expansions use takes to load (not run by default): PARAGON_LIBRARIES.
TEST_CASE ("SFZ: load times of the libraries' instruments", "[.loadtimes]")
{
    const juce::File folder (juce::SystemStats::getEnvironmentVariable ("PARAGON_LIBRARIES", {}));
    const std::vector<std::pair<const libraries::Library*, const char*>> wanted {
        { &libraries::meatbass(), "Programs/04_pizz.sfz" },
        { &libraries::salamanderGrand(), libraries::salamanderGrand().sfz.toRawUTF8() },
        { &libraries::versilianCollection(), "Idiophones/Struck Idiophones/Tubular Bells 1.sfz" },
        { &libraries::versilianCollection(), "Idiophones/Struck Idiophones/Woodblock.sfz" },
        { &libraries::versilianCollection(), "Idiophones/Struck Idiophones/Claves.sfz" },
        { &libraries::versilianCollection(), "Aerophones/Free Aerophones/Harmonica-Hohner-Super64 - Vib.sfz" },
        { &libraries::blackAndGreenGuitars(), "Programs/04-green_twang.sfz" },
        { &libraries::shinyguitar(), "Programs/main.sfz" },
        { &libraries::kayBanjo(), "FS KayBanjo (release mw1).sfz" },
        { &libraries::ganjo(), "ganjo.sfz" },
    };
    for (const auto& [library, path] : wanted)
    {
        const auto file = folder.getChildFile (library->folder).getChildFile (path);
        if (! file.existsAsFile())
            continue;
        const auto start = juce::Time::getMillisecondCounterHiRes();
        const auto instrument = synth::sfz::load (file, {}, nullptr);
        WARN (library->name << " / " << path << ": " << (juce::Time::getMillisecondCounterHiRes() - start) / 1000.0 << " s, "
              << (instrument != nullptr ? (int) instrument->regions.size() : -1) << " regions, "
              << (instrument != nullptr ? instrument->unreadable : -1) << " unreadable");
    }
}

TEST_CASE ("SFZ: the koto's styles load, and its bends move the pitch as the file says (report)", "[.kotocheck]")
{
    // PARAGON_KOTO: the unpacked koto's "#KOTO.sfz". Prints what was left out, the styles, and each bend's pitch
    // (cents from the note, every 20 ms, by zero crossings of the low-passed sound: it shows the shape, not exact
    // cents; the koto's D4 has its second harmonic 6.7 dB over its fundamental, so the readings sit near +1200).
    const juce::File file (juce::SystemStats::getEnvironmentVariable ("PARAGON_KOTO", {}));
    if (! file.existsAsFile())
        return;
    const auto start = juce::Time::getMillisecondCounterHiRes();
    const auto inst = synth::sfz::load (file);
    REQUIRE (inst != nullptr);
    WARN ("loaded in " << (juce::Time::getMillisecondCounterHiRes() - start) / 1000.0 << " s: " << (int) inst->regions.size()
          << " regions, " << (int) inst->samples.size() << " samples, " << inst->unreadable << " unreadable, keys "
          << inst->loKey << "-" << inst->hiKey << "\n" << inst->problems.joinIntoString ("\n"));
    juce::String styles;
    for (const auto& [key, label] : inst->switchLabels)
        styles << key << " " << label << "  ";
    WARN ("styles: " << styles);
    for (const auto sw : { 31, 36, 43 })
    {
        std::array<const synth::sfz::Region*, 8> chosen {};
        juce::String names;
        for (int turn = 0; turn < 2; ++turn)
        {
            const auto n = inst->select (62, 127, false, turn, 0.5f, 0, chosen.data(), (int) chosen.size(), sw);
            names << "turn " << turn << ": " << n << " [";
            for (int k = 0; k < n; ++k)
                names << inst->samples[(size_t) chosen[(size_t) k]->sample]->file.getFileName() << " sw" << chosen[(size_t) k]->switchKey
                      << " v" << chosen[(size_t) k]->loVel << "-" << chosen[(size_t) k]->hiVel << " pe" << (int) chosen[(size_t) k]->pitchEnvelopes.size()
                      << " d" << chosen[(size_t) k]->delaySeconds << ", ";
            names << "] ";
        }
        WARN ("switch " << sw << ": " << names);
    }
    for (const auto& [key, label] : inst->switchLabels)
    {
        SfzPlayer p (inst.get());
        p.on (key);       // the switch
        p.render (0.01);
        p.off (key);
        p.on (62);        // D4
        auto out = p.render (0.9)[0];
        // A one-pole low-pass at 600 Hz leaves the fundamental (D4, 294 Hz) to cross zero.
        auto z = 0.0f;
        const auto a = 1.0f - std::exp (-juce::MathConstants<float>::twoPi * 600.0f / (float) sampleRate);
        for (auto& x : out)
            x = (z += a * (x - z));
        juce::String line;
        for (double t = 0.02; t + 0.04 <= 0.9; t += 0.02)
        {
            const auto hz = frequency (out, (size_t) (t * sampleRate), (size_t) ((t + 0.04) * sampleRate));
            line << (hz > 0.0 ? juce::String (juce::roundToInt (1200.0 * std::log2 (hz / hzOf (62)))) : juce::String ("-")) << " ";
        }
        WARN (label << ": " << line);
    }
}

TEST_CASE ("SFZ + PRESS: a pressed note's recording keeps its press when it rings on after the key (its tail)", "[sfz][press]")
{
    // 1.3.0: a sample whose AMPEG_RELEASE outlasts the AMP is handed to a tail voice when the key goes up; the tail
    // carries on with its note's press (it would otherwise jump back to the plain note, or never be pressed).
    Folder f;
    writeSine (f.dir.getChildFile ("ring.wav"), hzOf (60), 3.0);
    const auto inst = synth::sfz::load (writeSfz (f.dir, "<region> sample=ring.wav key=60 ampeg_release=3\n"));
    REQUIRE (inst != nullptr);
    SfzPlayer p (inst.get());
    p.settings.modulation.bpm = 120.0;
    p.settings.press.on = true;
    p.settings.press.amount = 1.0f;
    p.settings.press.style = synth::press::hold;
    p.settings.press.division = 1;   // 1/8: the line 0.25 s after the strike
    p.settings.press.key = 9;        // A minor: C4 pressed one step lands on D4
    p.settings.press.scale = 2;
    p.settings.press.speed = 0.0f;
    p.on (60);
    const auto held = p.render (0.6);
    const auto semis = [] (const std::vector<float>& x, double from, double to)
    {
        return 12.0 * std::log2 (frequencyOf (x, (size_t) (from * sampleRate), (size_t) (to * sampleRate)) / hzOf (60));
    };
    CHECK_THAT (semis (held[0], 0.35, 0.58), WithinAbs (2.0, 0.03));
    p.off (60);
    const auto after = p.render (0.6);
    CHECK (rms (after[0], 9600, 24000) > 0.05);                      // it rings on
    CHECK_THAT (semis (after[0], 0.2, 0.5), WithinAbs (2.0, 0.03));   // still pressed

    // A short note let go before its press arrives: its tail carries on and is pressed on the line all the same.
    SfzPlayer q (inst.get());
    q.settings.modulation.bpm = 120.0;
    q.settings.press = p.settings.press;
    q.on (60);
    const auto struck = q.render (0.1);
    q.off (60);
    const auto rung = q.render (0.8);   // from 0.1 s: the line is at 0.25 s
    CHECK_THAT (semis (struck[0], 0.01, 0.09), WithinAbs (0.0, 0.05));
    CHECK_THAT (semis (rung[0], 0.3, 0.7), WithinAbs (2.0, 0.03));
}

// epic-choir (PARAGON_CHOIR: the unpacked folder): the four sections on oscillators 1-4 playing a progression, and each
// section's tuning and level by dynamic measured (a sketch for the gothic bank, before building on it).
TEST_CASE ("Render the epic-choir sketch", "[.choirsketch]")
{
    const juce::File dir (juce::SystemStats::getEnvironmentVariable ("PARAGON_CHOIR", {}));
    REQUIRE (dir.isDirectory());
    const auto folder = juce::File (juce::SystemStats::getEnvironmentVariable ("PARAGON_RENDER", "/tmp/paragon-render"));
    folder.createDirectory();
    const auto vowel = juce::SystemStats::getEnvironmentVariable ("PARAGON_CHOIR_VOWEL", "ah");
    Folder presets;
    auto processor = makeSfzProcessor (presets.dir);
    const auto setParam = [&] (const juce::String& id, float value)
    {
        auto* p = processor->getParameters().getParameter (id);
        REQUIRE (p != nullptr);
        p->setValueNotifyingHost (p->convertTo0to1 (value));
    };
    const char* parts[] { "B", "T", "A", "S" };
    const auto hold = juce::SystemStats::getEnvironmentVariable ("PARAGON_CHOIR_HOLD", "0") == "1";
    for (int i = 0; i < 4; ++i)
    {
        setParam (ParamIDs::osc (i, "SfzHold"), hold ? 1.0f : 0.0f);
        processor->loadSfz (i, dir.getChildFile (juce::String (parts[i]) + "_" + vowel + ".sfz"));
        REQUIRE (processor->waitForSfz (120000));
        REQUIRE (processor->getSfzInstrument (i) != nullptr);
        WARN (parts[i] << ": " << processor->getSfzInstrument (i)->regions.size() << " regions, " << processor->getSfzInstrument (i)->held << " held; "
              << processor->getSfzInstrument (i)->problems.joinIntoString ("; "));
        setParam (ParamIDs::osc (i, "On"), 1.0f);
        setParam (ParamIDs::osc (i, "Filter"), 0.0f);
        setParam (ParamIDs::osc (i, "Volume"), 0.7f);
    }
    setParam (ParamIDs::ampVel, 0.0f);
    setParam ("amp1Attack", 0.0f);
    setParam ("amp1Sustain", 1.0f);
    setParam ("amp1Release", 900.0f);
    setParam ("voices", 64.0f);
    processor->seedRandomForTest (1);

    // Each section alone: tuning (cents off at a recorded note and between) and level at p / mf / f.
    for (int i = 0; i < 4; ++i)
    {
        for (int j = 0; j < 4; ++j)
            setParam (ParamIDs::osc (j, "On"), j == i ? 1.0f : 0.0f);
        const auto inst = processor->getSfzInstrument (i);
        juce::String line;
        for (const auto cc : { 20, 64, 127 })
        {
            const auto lo = inst->loKey, hi = inst->hiKey;
            for (const auto key : { lo + 3, (lo + hi) / 2, hi - 2 })
            {
                juce::MidiBuffer midi;
                midi.addEvent (juce::MidiMessage::controllerEvent (1, 1, cc), 0);
                juce::AudioBuffer<float> b (2, blockSize);
                processor->processBlock (b, midi);
                processor->getKeyboardState().reset();
                juce::MidiBuffer on;
                on.addEvent (juce::MidiMessage::noteOn (1, key, 0.8f), 0);
                std::vector<float> out;
                for (int at = 0; at < (int) (3.0 * sampleRate); at += blockSize)
                {
                    b.clear();
                    juce::MidiBuffer none;
                    processor->processBlock (b, at == 0 ? on : none);
                    for (int s = 0; s < blockSize; ++s)
                        out.push_back (0.5f * (b.getSample (0, s) + b.getSample (1, s)));
                }
                juce::MidiBuffer off;
                off.addEvent (juce::MidiMessage::noteOff (1, key), 0);
                for (int at = 0; at < (int) (1.5 * sampleRate); at += blockSize)
                {
                    b.clear();
                    juce::MidiBuffer none;
                    processor->processBlock (b, at == 0 ? off : none);
                }
                double sum = 0.0;
                for (size_t s = (size_t) (0.5 * sampleRate); s < (size_t) (2.5 * sampleRate); ++s)
                    sum += out[s] * out[s];
                const auto rmsDb = 10.0 * std::log10 (sum / (2.0 * sampleRate) + 1e-20);
                const auto hz = frequency (out, (size_t) (0.6 * sampleRate), (size_t) (2.4 * sampleRate));
                const auto cents = 1200.0 * std::log2 (hz / hzOf (key));
                line << "cc" << cc << " key " << key << ": " << juce::String (rmsDb, 1) << " dB, " << juce::String (cents, 0) << " c; ";
            }
        }
        WARN (parts[i] << " " << line);
    }
    for (int j = 0; j < 4; ++j)
        setParam (ParamIDs::osc (j, "On"), 1.0f);

    struct Event { double beat; int type; int note; float value; };   // 0 on, 1 off, 3 CC1 (0-1)
    const auto render = [&] (const juce::String& name, std::vector<Event> events, double bpm, double tailSeconds)
    {
        std::stable_sort (events.begin(), events.end(), [] (const Event& a, const Event& b) { return a.beat < b.beat; });
        const auto spb = 60.0 / bpm;
        const auto total = (int) ((events.back().beat * spb + tailSeconds) * sampleRate);
        juce::AudioBuffer<float> out (2, total + blockSize), block (2, blockSize);
        size_t next = 0;
        for (int at = 0; at < total; at += blockSize)
        {
            juce::MidiBuffer midi;
            while (next < events.size() && (int) (events[next].beat * spb * sampleRate) < at + blockSize)
            {
                const auto& e = events[next++];
                const auto offset = juce::jlimit (0, blockSize - 1, (int) (e.beat * spb * sampleRate) - at);
                midi.addEvent (e.type == 0 ? juce::MidiMessage::noteOn (1, e.note, e.value)
                             : e.type == 1 ? juce::MidiMessage::noteOff (1, e.note)
                                           : juce::MidiMessage::controllerEvent (1, 1, juce::roundToInt (127.0f * e.value)), offset);
            }
            block.clear();
            processor->processBlock (block, midi);
            for (int c = 0; c < 2; ++c)
                out.copyFrom (c, at, block, c, 0, blockSize);
        }
        out.setSize (2, total, true);
        auto peak = 0.0f;
        double sum = 0.0;
        for (int c = 0; c < 2; ++c)
        {
            peak = juce::jmax (peak, out.getMagnitude (c, 0, total));
            for (int s = 0; s < total; ++s)
                sum += out.getSample (c, s) * out.getSample (c, s);
        }
        WARN (name << ": peak " << juce::String (juce::Decibels::gainToDecibels (peak), 1) << " dBFS, rms "
              << juce::String (10.0 * std::log10 (sum / (2.0 * total)), 1) << " dB");
        const auto file = folder.getChildFile (name + ".wav");
        file.deleteFile();
        juce::WavAudioFormat wav;
        std::unique_ptr<juce::OutputStream> stream (file.createOutputStream().release());
        auto writer = wav.createWriterFor (stream, juce::AudioFormatWriterOptions{}.withSampleRate (sampleRate).withNumChannels (2).withBitsPerSample (24));
        REQUIRE (writer != nullptr);
        writer->writeFromAudioSampleBuffer (out, 0, total);
    };
    // D minor, Dm Bb Gm A, voiced wide (bass D2-ish up to soprano), a bar each at 66 BPM, then Dm held 10 s; the wheel
    // rides p to f and back.
    const std::vector<std::vector<int>> chords { { 50, 57, 62, 65, 69, 74 }, { 46, 53, 62, 65, 70, 74 },
                                                 { 55, 58, 62, 67, 70, 74 }, { 57, 61, 64, 69, 73, 76 } };
    const auto progression = [&] (double wheelFrom, double wheelTo)
    {
        std::vector<Event> e;
        double beat = 0.0;
        for (int pass = 0; pass < 2; ++pass)
            for (const auto& chord : chords)
            {
                for (const auto k : chord)
                {
                    e.push_back ({ beat, 0, k, 0.8f });
                    e.push_back ({ beat + 3.9, 1, k, 0.0f });
                }
                beat += 4.0;
            }
        for (int s = 0; s <= 64; ++s)
        {
            const auto t = s / 64.0;
            e.push_back ({ t * beat, 3, 0, (float) (wheelFrom + (wheelTo - wheelFrom) * std::sin (juce::MathConstants<double>::pi * t)) });
        }
        for (const auto k : chords[0])
        {
            e.push_back ({ beat, 0, k, 0.8f });
            e.push_back ({ beat + (hold ? 16.0 : 11.0), 1, k, 0.0f });
        }
        e.push_back ({ beat, 3, 0, 0.7f });
        return e;
    };
    const juce::String tag = hold ? " hold" : "";
    render ("choir 1 dry " + vowel + tag, progression (0.25, 1.0), 66.0, 3.0);
    setParam ("reverbOn", 1.0f);
    setParam ("reverbType", 3.0f);   // CATHEDRAL
    setParam ("reverbSize", 0.85f);
    setParam ("reverbMix", 0.35f);
    setParam ("legionOn", 1.0f);
    setParam ("legionSize", 0.8f);
    render ("choir 2 cathedral " + vowel + tag, progression (0.25, 1.0), 66.0, 5.0);
}

//==============================================================================
// SFZ HOLD (1.6.0): unlooped recordings given a loop of their own.
namespace
{
    // A choir-like held note: five voices a few cents apart, each with its own vibrato, 12 harmonics, a 0.15 s attack,
    // steady, then a fade over its last 0.6 s (as epic-choir's recordings end); stereo (the right side a little
    // different). Or `struck`: falling 20 dB a second from the start (a plucked note).
    std::vector<float> writeVoices (const juce::File& file, double hz, double seconds, bool struck = false)
    {
        constexpr double rate = 48000.0;
        const auto frames = (int) (seconds * rate);
        juce::AudioBuffer<float> buffer (2, frames);
        buffer.clear();
        juce::Random random (11);
        for (int v = 0; v < 5; ++v)
        {
            const auto cents = (v - 2) * 6.0, vibHz = 5.0 + 0.3 * v, vibCents = 18.0;
            double phase = random.nextDouble(), vib = random.nextDouble();
            for (int i = 0; i < frames; ++i)
            {
                const auto t = i / rate;
                vib += vibHz / rate;
                const auto f = hz * std::exp2 ((cents + vibCents * std::sin (juce::MathConstants<double>::twoPi * vib)) / 1200.0);
                phase += f / rate;
                double sum = 0.0;
                for (int k = 1; k <= 12; ++k)
                    sum += std::sin (juce::MathConstants<double>::twoPi * k * phase) / k;
                const auto env = struck ? std::pow (10.0, -t) * juce::jmin (1.0, t / 0.005)
                                        : juce::jmin (1.0, t / 0.15) * juce::jlimit (0.0, 1.0, (seconds - t) / 0.6);
                buffer.addSample (0, i, (float) (0.06 * env * sum));
                buffer.addSample (1, i, (float) (0.06 * env * sum * (v % 2 == 0 ? 1.1 : 0.9)));
            }
        }
        file.deleteFile();
        file.getParentDirectory().createDirectory();
        juce::WavAudioFormat wav;
        std::unique_ptr<juce::OutputStream> stream (file.createOutputStream().release());
        auto options = juce::AudioFormatWriterOptions().withSampleRate (rate).withNumChannels (2).withBitsPerSample (32)
                           .withSampleFormat (juce::AudioFormatWriterOptions::SampleFormat::floatingPoint);
        auto writer = wav.createWriterFor (stream, options);
        REQUIRE (writer != nullptr);
        writer->writeFromAudioSampleBuffer (buffer, 0, frames);
        return std::vector<float> (buffer.getReadPointer (0), buffer.getReadPointer (0) + frames);
    }

    // The pitch in [from, to) by autocorrelation between 80 and 1000 Hz (zero crossings miscount a rich, many-voiced
    // sound): the first lag whose normalised correlation reaches 90% of the best.
    double pitchOf (const std::vector<float>& x, size_t from, size_t to)
    {
        const auto minLag = (int) (sampleRate / 1000.0), maxLag = (int) (sampleRate / 80.0);
        std::vector<double> r ((size_t) maxLag + 1, 0.0);
        double best = 0.0;
        for (int lag = minLag; lag <= maxLag; ++lag)
        {
            double xy = 0.0, xx = 0.0, yy = 0.0;
            for (auto i = from; i + (size_t) lag < to; ++i)
            {
                xy += (double) x[i] * x[i + (size_t) lag];
                xx += (double) x[i] * x[i];
                yy += (double) x[i + (size_t) lag] * x[i + (size_t) lag];
            }
            r[(size_t) lag] = xx > 0.0 && yy > 0.0 ? xy / std::sqrt (xx * yy) : 0.0;
            best = juce::jmax (best, r[(size_t) lag]);
        }
        for (int lag = minLag + 1; lag < maxLag; ++lag)
            if (r[(size_t) lag] >= 0.9 * best && r[(size_t) lag] >= r[(size_t) lag - 1] && r[(size_t) lag] >= r[(size_t) lag + 1])
                return sampleRate / lag;
        return 0.0;
    }

    double rmsDb (const std::vector<float>& x, size_t from, size_t to)
    {
        double sum = 0.0;
        for (auto i = from; i < to; ++i)
            sum += (double) x[i] * x[i];
        return 10.0 * std::log10 (sum / (double) juce::jmax<size_t> (1, to - from) + 1e-20);
    }
}

TEST_CASE ("SFZ HOLD: a loop found in the steady part of a held note, none in a struck or short one", "[sfz][sfzhold]")
{
    Folder f;
    const auto held = writeVoices (f.dir.getChildFile ("held.wav"), 220.0, 5.0);
    const auto struck = writeVoices (f.dir.getChildFile ("struck.wav"), 220.0, 5.0, true);
    std::vector<float> heldRight (held.size());
    for (size_t i = 0; i < held.size(); ++i)
        heldRight[i] = held[i];
    const auto loop = synth::sfz::findHold (held.data(), heldRight.data(), (juce::int64) held.size(), 48000.0);
    REQUIRE (loop.found);
    // After the attack and before the fade (which starts at 4.4 s); at least 0.4 s long; the seam well matched.
    CHECK (loop.start > (juce::int64) (0.45 * 48000));
    CHECK (loop.end < (juce::int64) (4.4 * 48000));
    CHECK (loop.end - loop.start > (juce::int64) (0.4 * 48000));
    CHECK (loop.match > 0.5f);   // five voices beating and each with its own vibrato never line up exactly
    CHECK (loop.crossfade > 1000);
    CHECK_FALSE (synth::sfz::findHold (struck.data(), struck.data(), (juce::int64) struck.size(), 48000.0).found);
    CHECK_FALSE (synth::sfz::findHold (held.data(), held.data(), (juce::int64) (1.0 * 48000), 48000.0).found);
}

TEST_CASE ("SFZ HOLD: across the seam the loop keeps its level and has no step", "[sfz][sfzhold]")
{
    Folder f;
    auto left = writeVoices (f.dir.getChildFile ("held.wav"), 196.0, 5.0);
    auto right = left;
    const auto original = left;
    const auto loop = synth::sfz::findHold (left.data(), right.data(), (juce::int64) left.size(), 48000.0);
    REQUIRE (loop.found);
    synth::sfz::applyHold (left.data(), right.data(), loop);
    // Played as the engine does: to END, then from START, three times round.
    std::vector<float> played (left.begin(), left.begin() + (std::ptrdiff_t) loop.end + 1);
    for (int pass = 0; pass < 3; ++pass)
        played.insert (played.end(), left.begin() + (std::ptrdiff_t) loop.start, left.begin() + (std::ptrdiff_t) loop.end + 1);
    // The biggest step from one sample to the next at each seam, against the biggest anywhere in the steady part.
    float steadiest = 0.0f;
    for (auto i = (size_t) loop.start + 1; i <= (size_t) loop.end; ++i)
        steadiest = juce::jmax (steadiest, std::abs (original[i] - original[i - 1]));
    const auto length = (size_t) (loop.end - loop.start + 1);
    const auto e = (size_t) loop.end + 1, s0 = (size_t) loop.start, c = (size_t) loop.crossfade;
    // Through the crossfade the level stays between the two stretches it joins (within 1.5 dB of the nearer).
    const auto tailDb = rmsDb (original, e - c, e), leadDb = rmsDb (original, s0 - c, s0);
    for (int pass = 1; pass <= 3; ++pass)
    {
        const auto seam = e + (size_t) (pass - 1) * length;
        float step = 0.0f;
        for (auto i = seam - 4; i < seam + 4; ++i)
            step = juce::jmax (step, std::abs (played[i] - played[i - 1]));
        CHECK (step < 1.05f * steadiest);
        const auto through = rmsDb (played, seam - c, seam);
        CHECK (through > juce::jmin (tailDb, leadDb) - 1.5);
        CHECK (through < juce::jmax (tailDb, leadDb) + 1.5);
        // After the seam: the recording from START, exactly.
        CHECK (std::equal (played.begin() + (std::ptrdiff_t) seam, played.begin() + (std::ptrdiff_t) (seam + 2400),
                           original.begin() + (std::ptrdiff_t) s0));
    }
}

TEST_CASE ("SFZ HOLD: in the plugin a held note lasts as long as the key, and off it ends with its recording", "[sfz][sfzhold]")
{
    Folder f, presets;
    writeVoices (f.dir.getChildFile ("samples/a3.wav"), hzOf (57), 4.0);
    writeVoices (f.dir.getChildFile ("samples/pluck.wav"), hzOf (64), 4.0, true);
    writeSine (f.dir.getChildFile ("samples/rel.wav"), hzOf (57), 0.2);
    const auto file = writeSfz (f.dir, "<region> sample=samples/a3.wav lokey=50 hikey=60 pitch_keycenter=57\n"
                                       "<region> sample=samples/pluck.wav lokey=61 hikey=70 pitch_keycenter=64\n"
                                       "<region> sample=samples/rel.wav lokey=50 hikey=60 pitch_keycenter=57 trigger=release\n");
    auto processor = makeSfzProcessor (presets.dir);
    const auto setParam = [&] (const juce::String& id, float value)
    {
        auto* p = processor->getParameters().getParameter (id);
        REQUIRE (p != nullptr);
        p->setValueNotifyingHost (p->convertTo0to1 (value));
    };
    setParam (ParamIDs::osc (0, "Filter"), 0.0f);
    setParam (ParamIDs::ampVel, 0.0f);
    setParam ("amp1Attack", 0.0f);
    setParam ("amp1Sustain", 1.0f);
    processor->loadSfz (0, file);
    REQUIRE (processor->waitForSfz());
    REQUIRE (processor->getSfzInstrument (0) != nullptr);
    CHECK (processor->getSfzInstrument (0)->held == 0);
    const auto offNote = playNote (*processor, 57, 10.0);
    // Off: silent once the 4 s recording has ended.
    CHECK (rmsDb (offNote, (size_t) (6.0 * sampleRate), (size_t) (9.5 * sampleRate)) < -100.0);

    setParam (ParamIDs::osc (0, "SfzHold"), 1.0f);
    processor->runTimerForTest();        // the switch loads it again (from the timer's check)
    REQUIRE (processor->waitForSfz());
    const auto instrument = processor->getSfzInstrument (0);
    REQUIRE (instrument != nullptr);
    CHECK (instrument->held == 1);   // the held note only: not the pluck, not the release sample
    for (const auto& r : instrument->regions)
        CHECK (r.loops() == (! r.release && r.keyCenter == 57.0f));
    const auto onNote = playNote (*processor, 57, 10.0);
    // On: still sounding at 9 s, within 1.5 dB of its level at 2 s, at its pitch; the first 3 s as the recording.
    const auto early = rmsDb (onNote, (size_t) (1.5 * sampleRate), (size_t) (2.5 * sampleRate));
    const auto late = rmsDb (onNote, (size_t) (8.5 * sampleRate), (size_t) (9.5 * sampleRate));
    CHECK (std::abs (late - early) < 1.5);
    CHECK_THAT (rmsDb (offNote, (size_t) (1.5 * sampleRate), (size_t) (2.5 * sampleRate)), Catch::Matchers::WithinAbs (early, 0.01));
    CHECK_THAT (pitchOf (onNote, (size_t) (8.0 * sampleRate), (size_t) (8.3 * sampleRate)), Catch::Matchers::WithinRel (hzOf (57), 0.02));
    // No click anywhere: the biggest step from sample to sample after 1 s no bigger than in the recording's first 3 s.
    float before = 0.0f, after = 0.0f;
    for (auto i = (size_t) sampleRate; i < (size_t) (3.0 * sampleRate); ++i)
        before = juce::jmax (before, std::abs (onNote[i] - onNote[i - 1]));
    for (auto i = (size_t) (3.0 * sampleRate); i < (size_t) (9.9 * sampleRate); ++i)
        after = juce::jmax (after, std::abs (onNote[i] - onNote[i - 1]));
    CHECK (after < 1.1f * before);
    // The pluck isn't held: it dies away as recorded.
    const auto pluck = playNote (*processor, 64, 6.0);
    CHECK (rmsDb (pluck, (size_t) (4.5 * sampleRate), (size_t) (5.5 * sampleRate)) < -100.0);
    // Switched off again: as recorded.
    setParam (ParamIDs::osc (0, "SfzHold"), 0.0f);
    processor->runTimerForTest();
    REQUIRE (processor->waitForSfz());
    CHECK (processor->getSfzInstrument (0)->held == 0);
    const auto again = playNote (*processor, 57, 10.0);
    REQUIRE (again.size() == offNote.size());
    CHECK (std::equal (again.begin(), again.end(), offNote.begin()));
}

namespace bankcheck
{
    // A bought bank's patches (a Zampler bank, say), played to hear them: each a phrase by its type (the bank's
    // two-letter prefix): BS a bass riff, LD a lead line, PD / KY / SY chords, AR held notes (their samples already
    // move), at 100 BPM in A minor, dry, through a plain AMP.
    struct Event { double at; int note; bool on; };

    std::vector<Event> phraseFor (const juce::String& type)
    {
        constexpr auto beat = 0.6;
        std::vector<Event> e;
        const auto note = [&e] (double from, double length, int n) { e.push_back ({ from, n, true }); e.push_back ({ from + length, n, false }); };
        if (type == "BS")
        {
            const int riff[] = { 33, 33, 45, 33, 36, 33, 38, 40 };
            for (int bar = 0; bar < 2; ++bar)
                for (int k = 0; k < 8; ++k)
                    note ((bar * 8 + k) * beat / 2, beat * 0.42, riff[k] - (bar == 1 && k > 5 ? 2 : 0));
            note (8 * beat, 4 * beat, 33);
        }
        else if (type == "LD")
        {
            const int line[] = { 57, 60, 64, 62, 60, 59, 57, 64 };
            for (int k = 0; k < 8; ++k)
                note (k * beat, beat * 0.9, line[k]);
            note (8 * beat, 4 * beat, 69);
        }
        else if (type == "AR" || type == "FX" || type == "VOX" || type == "AT" || type == "Xtra" || type == "")   // held notes (effects, vocals, atmospheres, extras: their samples move)
        {
            note (0.0, 6 * beat, 45);
            note (6 * beat, 6 * beat, 52);
        }
        else if (type == "DR")   // (Viral Injection's one drum patch: a beat on a few keys)
        {
            const int hits[] = { 48, 50, 52, 50, 48, 48, 52, 53 };
            for (int bar = 0; bar < 2; ++bar)
                for (int k = 0; k < 8; ++k)
                    note ((bar * 8 + k) * beat / 2, beat * 0.4, hits[k]);
        }
        else
        {
            const std::vector<std::vector<int>> chords { { 57, 60, 64 }, { 53, 57, 60 }, { 55, 59, 62 }, { 57, 60, 64 } };
            for (size_t c = 0; c < chords.size(); ++c)
                for (const auto n : chords[c])
                    note ((double) c * 3 * beat, (c + 1 == chords.size() ? 4.0 : 2.85) * beat, n);
        }
        std::stable_sort (e.begin(), e.end(), [] (const Event& a, const Event& b) { return a.at < b.at; });
        return e;
    }

    std::array<std::vector<float>, 2> play (const synth::sfz::Instrument* inst, const juce::String& type)
    {
        SfzPlayer p (inst);
        p.settings.amp.envelope.releaseMs = 250.0f;
        const auto events = phraseFor (type);
        std::array<std::vector<float>, 2> clip;
        double now = 0.0;
        for (size_t i = 0; i <= events.size(); ++i)
        {
            const auto until = i < events.size() ? events[i].at : now + 2.0;
            if (until > now)
            {
                const auto piece = p.render (until - now);
                for (int c = 0; c < 2; ++c)
                    clip[(size_t) c].insert (clip[(size_t) c].end(), piece[(size_t) c].begin(), piece[(size_t) c].end());
                now = until;
            }
            if (i < events.size())
            {
                if (events[i].on) p.on (events[i].note, 0.8f);
                else              p.off (events[i].note);
            }
        }
        return clip;
    }

    float rmsDbOf (const std::array<std::vector<float>, 2>& clip)
    {
        double power = 0.0;
        for (const auto& ch : clip)
            for (const auto v : ch)
                power += (double) v * v;
        return juce::Decibels::gainToDecibels ((float) std::sqrt (power / (2.0 * (double) juce::jmax<size_t> (1, clip[0].size()))));
    }

    float peakOf (const std::array<std::vector<float>, 2>& clip)
    {
        float peak = 0.0f;
        for (const auto& ch : clip)
            for (const auto v : ch)
                peak = juce::jmax (peak, std::abs (v));
        return peak;
    }

    juce::Array<juce::File> patchesIn (const juce::File& folder)
    {
        juce::Array<juce::File> files;
        folder.findChildFiles (files, juce::File::findFiles, false, "*.sfz");
        files.sort();
        return files;
    }
}

TEST_CASE ("SFZ: a bought bank's patches load, loop and play (report, and a clip of each)", "[.bankcheck]")
{
    // PARAGON_BANK: a folder of SFZ patches; PARAGON_RENDER: where the clips go (each at rms -18 dB, peaks under -1).
    const juce::File folder (juce::SystemStats::getEnvironmentVariable ("PARAGON_BANK", {}));
    const juce::File out (juce::SystemStats::getEnvironmentVariable ("PARAGON_RENDER", {}));
    REQUIRE (folder.isDirectory());
    const auto files = bankcheck::patchesIn (folder);
    int loaded = 0;
    for (const auto& file : files)
    {
        const auto name = file.getFileNameWithoutExtension();
        const auto inst = synth::sfz::load (file);
        if (inst == nullptr)
        {
            std::printf ("DIDN'T LOAD: %s\n", name.toRawUTF8());
            continue;
        }
        ++loaded;
        int looped = 0;
        for (const auto& region : inst->regions)
            looped += region.loop != synth::sfz::Region::Loop::none ? 1 : 0;
        // The patch's type: its first word (LD, BS, VOX, Xtra...).
        const auto word = name.upToFirstOccurrenceOf (" ", false, false);
        const auto clip = bankcheck::play (inst.get(), word.equalsIgnoreCase ("Xtra") ? juce::String ("Xtra") : word.toUpperCase());
        const auto peak = bankcheck::peakOf (clip);
        const auto rmsDb = bankcheck::rmsDbOf (clip);
        std::printf ("%-34s %3d regions, keys %3d-%3d, looped %3d, peak %6.1f dBFS, rms %6.1f dB%s%s\n", name.toRawUTF8(),
                     (int) inst->regions.size(), inst->loKey, inst->hiKey, looped, juce::Decibels::gainToDecibels (peak), rmsDb,
                     inst->problems.isEmpty() ? "" : "  PROBLEMS: ", inst->problems.joinIntoString ("; ").toRawUTF8());
        if (out == juce::File())
            continue;
        out.createDirectory();
        const auto gain = juce::jmin (juce::Decibels::decibelsToGain (-18.0f - rmsDb), juce::Decibels::decibelsToGain (-1.0f) / juce::jmax (1.0e-6f, peak));
        juce::AudioBuffer<float> buffer (2, (int) clip[0].size());
        for (int c = 0; c < 2; ++c)
            for (int i = 0; i < buffer.getNumSamples(); ++i)
                buffer.setSample (c, i, clip[(size_t) c][(size_t) i] * gain);
        const auto wavFile = out.getChildFile (name + ".wav");
        wavFile.deleteFile();
        juce::WavAudioFormat wav;
        std::unique_ptr<juce::AudioFormatWriter> writer (wav.createWriterFor (new juce::FileOutputStream (wavFile), sampleRate, 2, 24, {}, 0));
        REQUIRE (writer != nullptr);
        writer->writeFromAudioSampleBuffer (buffer, 0, buffer.getNumSamples());
    }
    std::printf ("%d of %d patches loaded\n", loaded, files.size());
    CHECK (loaded == files.size());
}

#include "rigs/RigBuilder.h"
#include "rigs/RigLibrary.h"

TEST_CASE ("SFZ: a bought bank made into user presets, one a patch, each loading and sounding in the plugin", "[.bankpresets]")
{
    // PARAGON_BANK: the bank's folder (its name is how the presets find it: "{sfz:<folder>}/<patch>.sfz", looked for in
    // the presets folder's Libraries); PARAGON_PRESETS: where the preset files go; PARAGON_BANK_TITLE: the bank's name
    // for the notes. The patches as sampled: no filter, the DELAY and REVERB on, the AMP only shaping the end of a note; each at
    // the same loudness on its phrase (rms -18 dB, by PRESET LEVEL); the LIMITER as a -1 dBFS ceiling for chords.
    // Leads, pads and keys in bank D, basses, synths and arps in bank E.
    const juce::File folder (juce::SystemStats::getEnvironmentVariable ("PARAGON_BANK", {}));
    const juce::File out (juce::SystemStats::getEnvironmentVariable ("PARAGON_PRESETS", {}));
    const auto title = juce::SystemStats::getEnvironmentVariable ("PARAGON_BANK_TITLE", folder.getFileName());
    REQUIRE (folder.isDirectory());
    REQUIRE (out != juce::File());
    out.createDirectory();
    struct Kind { const char* prefix; const char* tag; int bank; float releaseMs; };
    const Kind kinds[] { { "LD", "Lead", 3, 300.0f }, { "PD", "Pad", 3, 1200.0f }, { "KY", "Keys", 3, 600.0f },
                         { "BS", "Bass", 4, 200.0f }, { "SY", "Synth", 4, 600.0f }, { "AR", "Arp", 4, 600.0f },
                         { "FX", "FX", 3, 1200.0f }, { "DR", "Drum", 4, 300.0f }, { "PL", "Pluck", 3, 600.0f },
                         { "VOX", "Vox", 3, 1200.0f }, { "VO", "Vox", 3, 1200.0f }, { "IN", "Instrument", 3, 600.0f }, { "AT", "Atmos", 3, 1200.0f }, { "Xtra", "Xtra", 4, 600.0f },
                         { "", "Other", 4, 600.0f } };   // "": anything no other prefix takes (Trickster's "1 Welcome")
    int numbers[5] {};
    RigLibrary library (out);
    std::vector<std::pair<Rig, juce::File>> made;
    for (const auto& kind : kinds)
        for (const auto& file : bankcheck::patchesIn (folder))
        {
            const auto name = file.getFileNameWithoutExtension();
            if (juce::String (kind.prefix).isEmpty())
            {
                // The catch-all: only files no other kind takes.
                bool taken = false;
                for (const auto& other : kinds)
                    taken = taken || (juce::String (other.prefix).isNotEmpty() && name.startsWithIgnoreCase (juce::String (other.prefix) + " "));
                if (taken)
                    continue;
            }
            else if (! name.startsWithIgnoreCase (juce::String (kind.prefix) + " "))
                continue;
            const auto inst = synth::sfz::load (file);
            REQUIRE (inst != nullptr);
            const auto rmsDb = bankcheck::rmsDbOf (bankcheck::play (inst.get(), kind.prefix));
            // PARAGON_PRESET_BANK (A-E): every preset in that one bank instead (several banks auditioned at once).
            const auto forced = juce::SystemStats::getEnvironmentVariable ("PARAGON_PRESET_BANK", {}).trim().toUpperCase();
            const auto bankIndex = forced.length() == 1 && forced[0] >= 'A' && forced[0] <= 'E' ? (int) (forced[0] - 'A') : kind.bank;
            rigbuilder::Builder b (name, ++numbers[bankIndex], { kind.tag, "Sampled", title },
                                   title + ": the patch \"" + name + "\" as it was sampled, a note every 4 semitones from C1 to C5. "
                                   "No filter; the DELAY and REVERB on. Needs the " + folder.getFileName()
                                   + " folder in PR7-K's Libraries folder (your presets folder's Libraries).");
            b.rig.bank = bankIndex;
            b.osc (0, "Wave", (float) synth::OscWave::sfz).osc (0, "Filter", 0.0f)
             .set (ParamIDs::ampVel, 0.0f).ampEnvelope (0.0f, 300.0f, 1.0f, kind.releaseMs).set (ParamIDs::ampReleaseCurve, -1.0f)
             .set (ParamIDs::voices, 32.0f)
             .set (ParamIDs::limitOn, 1.0f).set (ParamIDs::limitCeiling, -1.0f)
             // (the owner's ask) the DELAY and REVERB on at their own settings: 1/4 at 35% into 25%, a 50% digital room at 28%
             .set (ParamIDs::delayOn, 1.0f).set (ParamIDs::reverbOn, 1.0f)
             .set (ParamIDs::patchLevel, juce::jlimit (ParamRanges::gainMinDb, ParamRanges::gainMaxDb, -18.0f - rmsDb));
            b.rig.sfz[0] = "{sfz:" + folder.getFileName() + "}/" + file.getFileName();
            // PARAGON_FAVOURITES: the patches starred so far (a "|" list), kept starred in the new files.
            b.rig.favourite = juce::StringArray::fromTokens (juce::SystemStats::getEnvironmentVariable ("PARAGON_FAVOURITES", {}), "|", "").contains (name);
            const auto saved = library.saveAsNew (b.rig);
            REQUIRE (saved.existsAsFile());
            made.push_back ({ b.rig, saved });
        }
    std::printf ("%d presets written to %s\n", (int) made.size(), out.getFullPathName().toRawUTF8());

    // Each one, read back from its file, in a plugin whose Libraries folder holds the bank: it loads and sounds.
    const juce::File temp = juce::File::getSpecialLocation (juce::File::tempDirectory).getChildFile ("PR7K-bankpresets-" + juce::Uuid().toString());
    temp.getChildFile ("Libraries").createDirectory();
    REQUIRE (folder.createSymbolicLink (temp.getChildFile ("Libraries").getChildFile (folder.getFileName()), true));
    int silent = 0;
    for (const auto& [rig, file] : made)
    {
        INFO (rig.name);
        const auto xml = juce::XmlDocument::parse (file);
        REQUIRE (xml != nullptr);
        const auto read = Rig::fromXml (*xml);
        REQUIRE (read.has_value());
        ParagonX1AudioProcessor p;
        p.useRigFolder (temp);
        p.setPlayConfigDetails (0, 2, sampleRate, 512);
        p.prepareToPlay (sampleRate, 512);
        p.loadRig (RigLibrary::Entry { *read, file, false });
        REQUIRE (p.waitForSfz());
        juce::AudioBuffer<float> buffer (2, 512);
        double power = 0.0;
        for (int block = 0; block < 100; ++block)
        {
            juce::MidiBuffer midi;
            if (block == 0)
                midi.addEvent (juce::MidiMessage::noteOn (1, rig.tags.contains ("Bass") ? 36 : 57, 0.8f), 0);
            buffer.clear();
            p.processBlock (buffer, midi);
            power += buffer.getRMSLevel (0, 0, 512) * buffer.getRMSLevel (0, 0, 512);
        }
        const auto db = juce::Decibels::gainToDecibels ((float) std::sqrt (power / 100.0));
        if (db < -60.0f)
        {
            ++silent;
            std::printf ("SILENT: %s (%.1f dB)\n", rig.name.toRawUTF8(), db);
        }
    }
    temp.deleteRecursively();
    CHECK (silent == 0);
}

TEST_CASE ("SFZ: bouncing never runs out of streams waiting for the disk thread to clear the ones let go (1.76.0)", "[sfz]")
{
    // An offline render can start notes faster than a disk thread starved of CPU clears the streams let go of: they
    // sat "freed, not yet cleared" and new notes found none, playing only their heads (the bit-for-bit test failed so,
    // now and then, under load). Bouncing takes such a stream back itself.
    using synth::sfz::Streamer;
    Streamer streamer;
    synth::sfz::StreamSource source;   // no file: never read here
    source.length = 96000;
    source.headFrames = 12000;
    std::array<bool, Streamer::maxStreams> none {};
    for (int round = 0; round < 50; ++round)
    {
        for (int k = 0; k < Streamer::maxStreams; ++k)
            REQUIRE (streamer.claim (source, true) >= 0);
        CHECK (streamer.claim (source, true) == -1);   // all in use: none taken from a note still playing
        streamer.release (none);                       // all let go at once: the disk thread may not have cleared any
    }
}

// (1.78.0) A section of real files, reported: PARAGON_SECTION="<file>|low|high;<file>|low|high;..."
TEST_CASE ("SFZ: a section of real files (report)", "[.sectionprobe]")
{
    if (juce::SystemStats::getEnvironmentVariable ("PARAGON_SECTION", {}).isEmpty())
        return;
    std::vector<synth::sfz::SectionPart> parts;
    for (const auto& item : juce::StringArray::fromTokens (juce::SystemStats::getEnvironmentVariable ("PARAGON_SECTION", {}), ";", ""))
    {
        const auto cells = juce::StringArray::fromTokens (item, "|", "");
        parts.push_back ({ juce::File (cells[0]), cells[1].getIntValue(), cells[2].getIntValue() });
        const auto one = synth::sfz::load (juce::File (cells[0]));
        if (one == nullptr) { std::printf ("%s: null\n", cells[0].toRawUTF8()); continue; }
        std::printf ("%s: %d regions, keys %d-%d, switches %d-%d default %d\n", one->name.toRawUTF8(), (int) one->regions.size(),
                     one->loKey, one->hiKey, one->switchLo, one->switchHi, one->switchDefault);
        for (const auto& [k, l] : one->switchLabels)
            std::printf ("   %d %s -> %s\n", k, l.toRawUTF8(), synth::sfz::articulationKind (l).toRawUTF8());
    }
    const auto inst = synth::sfz::loadSection (parts);
    REQUIRE (inst != nullptr);
    std::printf ("section: %d regions, keys %d-%d, switches %d-%d default %d\n", (int) inst->regions.size(), inst->loKey, inst->hiKey,
                 inst->switchLo, inst->switchHi, inst->switchDefault);
    for (const auto& [k, l] : inst->switchLabels)
    {
        int n = 0;
        for (const auto& r : inst->regions)
            n += r.switchKey == k ? 1 : 0;
        std::printf ("   %d %s: %d regions\n", k, l.toRawUTF8(), n);
    }
    for (const auto& p : inst->problems)
        std::printf ("   problem: %s\n", p.toRawUTF8());
}
