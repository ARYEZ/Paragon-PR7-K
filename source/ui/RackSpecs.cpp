#include "RackSpecs.h"

#include "dsp/effects/Sweep.h"
#include "dsp/effects/Wobble.h"
#include "dsp/effects/TranceGate.h"
#include "dsp/effects/Redline.h"
#include "dsp/effects/FreezeTag.h"
#include "dsp/effects/Crossroads.h"
#include "dsp/effects/Gearworks.h"
#include "dsp/synth/Ragtime.h"
#include "dsp/synth/Runner.h"
#include "dsp/synth/Relentless.h"
#include "dsp/synth/Bloodrush.h"
#include "dsp/synth/Press.h"
#include "dsp/synth/Ornament.h"
#include "dsp/synth/Cartridge.h"
#include "dsp/effects/Scratch.h"
#include "dsp/effects/Flip.h"
#include "dsp/synth/Polymeter.h"

#include "ui/DownpourPage.h"

#include "dsp/effects/Wah.h"
#include "dsp/effects/Echoes.h"

#include "EqDisplay.h"
#include "LedDisplay.h"
#include "Parameters.h"
#include "ParagonLookAndFeel.h"
#include "dsp/eq/EqDesign.h"
#include "dsp/effects/Delay.h"
#include "dsp/effects/Drive.h"
#include "dsp/effects/Glitch.h"
#include "dsp/effects/LoFi.h"
#include "dsp/effects/Modulation.h"
#include "dsp/effects/Reverb.h"

namespace
{
    const auto orange = LedDisplay::ledOrange;

    juce::RangedAudioParameter& parameterOf (ParagonX1AudioProcessor& p, const juce::String& id)
    {
        return *p.getParameters().getParameter (id);
    }

    float valueOf (ParagonX1AudioProcessor& p, const juce::String& id)
    {
        return p.getParameters().getRawParameterValue (id)->load();
    }

    juce::String textOf (ParagonX1AudioProcessor& p, const juce::String& id)
    {
        return parameterOf (p, id).getCurrentValueAsText();
    }

    // Sets a parameter as one gesture (one undo step).
    void setValue (ParagonX1AudioProcessor& p, const juce::String& id, float plain)
    {
        auto& parameter = parameterOf (p, id);
        parameter.beginChangeGesture();
        parameter.setValueNotifyingHost (parameter.convertTo0to1 (plain));
        parameter.endChangeGesture();
    }

    void toggle (ParagonX1AudioProcessor& p, const juce::String& id)
    {
        setValue (p, id, valueOf (p, id) > 0.5f ? 0.0f : 1.0f);
    }

    // A number in the screen's seven-segment digits ("-4.2", "5.0"), `h`
    // high, from `topLeft`; returns where it ends.
    float drawNumber (juce::Graphics& g, const juce::String& text, juce::Point<float> topLeft, float h)
    {
        auto x = topLeft.x;
        const auto w = h * 0.62f;
        for (auto c : text)
        {
            if (c == '.')
            {
                g.setColour (orange);
                g.fillRect (juce::Rectangle<float> (h * 0.12f, h * 0.12f).withPosition (x - h * 0.02f, topLeft.y + h * 0.86f));
                x += h * 0.16f;
                continue;
            }
            LedDisplay::drawDigit (g, c, { x, topLeft.y, w, h }, orange);
            x += w + h * 0.08f;
        }
        return x;
    }

    void line (juce::Graphics& g, const juce::String& text, juce::Rectangle<float> area, float size)
    {
        g.setColour (orange);
        g.setFont (juce::FontOptions (size));
        g.drawText (text, area, juce::Justification::centredLeft, false);
    }

    // The right-hand column of a readout: lines of text from the top.
    void column (juce::Graphics& g, juce::Rectangle<float> area, const juce::StringArray& lines, float size)
    {
        for (const auto& text : lines)
            line (g, text, area.removeFromTop (size * 1.55f), size);
    }

    // A bar across the bottom of a readout, filled in the menus' gradient to `fraction`.
    void bar (juce::Graphics& g, juce::Rectangle<float> area, float fraction)
    {
        g.setColour (orange.withAlpha (0.15f));
        g.fillRect (area);
        const auto filled = area.withWidth (area.getWidth() * juce::jlimit (0.0f, 1.0f, fraction));
        g.setGradientFill (ParagonLookAndFeel::menuHighlight (area));
        g.fillRect (filled);
    }

    float xForFrequency (juce::Rectangle<float> area, double hz)
    {
        return area.getX() + (float) (std::log (juce::jlimit (20.0, 20000.0, hz) / 20.0) / std::log (1000.0)) * area.getWidth();
    }
}

std::array<RackUnit::Spec, 4> makeRackSpecs (ParagonX1AudioProcessor& p, RackActions actions)
{
    using namespace ParamIDs;
    std::array<RackUnit::Spec, 4> specs;

    //==========================================================================
    // ECHELON
    {
        auto& s = specs[0];
        s.number = 1;
        s.name = "ECHELON";
        s.kind = "PARAMETRIC EQUALIZER";
        s.series = "PR7-K SERIES  24 BANDS";
        s.onParameterIds = { eqOn };
        s.powerTooltip = "ECHELON on or off. Click POWER (the word) or EDIT for its page";
        s.keys[0] = { "AUTO GAIN", "Keeps the level the same as you EQ, so louder doesn't fool you",
                      [&p] { return valueOf (p, eqAutoGain) > 0.5f; }, [&p] { toggle (p, eqAutoGain); } };
        s.keys[1] = { "ANALYSER", "The spectrum in and out, on ECHELON's page",
                      [actions] { return actions.analyserOn && actions.analyserOn(); },
                      [actions] { if (actions.setAnalyser) actions.setAnalyser (! actions.analyserOn()); } };
        s.keys[2] = { "MATCH", "Opens MATCH on ECHELON's page: make your sound's tone like a reference's",
                      [] { return false; }, [actions] { if (actions.openMatch) actions.openMatch(); } };
        s.knobs = { RackUnit::Knob { eqOutput, "OUTPUT" }, RackUnit::Knob { eqGainScale, "GAIN SCALE" } };
        s.ladderTitle = "DYN";
        s.ladderMarks = { 12.0f, 6.0f, 3.0f, 1.0f, 0.5f };
        s.ladderLabels = { "12", "6", "3", "1", ".5" };
        s.ladderReading = [&p]
        {
            // How far the dynamic bands are moving now.
            const auto settings = p.getEqSettings();
            float most = -100.0f;
            for (int band = 0; band < eq::ParametricEq::numBands; ++band)
                if (settings.bands[(size_t) band].isActive() && settings.bands[(size_t) band].isDynamic())
                    most = juce::jmax (most, std::abs (p.getEqDynamics (band).changeDb));
            return most;
        };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.035f, glass.getHeight() * 0.12f);
            auto graph = content.removeFromLeft (content.getWidth() * 0.62f);
            const auto settings = EqBands (p).live();
            const auto rate = p.getSampleRate() > 0.0 ? p.getSampleRate() : 48000.0;
            std::array<eq::Design, eq::ParametricEq::numBands> designs;
            for (size_t i = 0; i < designs.size(); ++i)
                designs[i] = eq::design (settings.bands[i], rate, settings.gainScale);
            const auto yFor = [&graph] (double db) { return graph.getCentreY() - (float) juce::jlimit (-13.0, 13.0, db) / 12.0f * graph.getHeight() * 0.46f; };

            g.setColour (orange.withAlpha (0.14f));
            g.drawHorizontalLine (juce::roundToInt (graph.getCentreY()), graph.getX(), graph.getRight());
            for (const auto hz : { 100.0, 1000.0, 10000.0 })
                g.drawVerticalLine (juce::roundToInt (xForFrequency (graph, hz)), graph.getY(), graph.getBottom());

            juce::Path curve;
            for (auto x = graph.getX(); x <= graph.getRight(); x += 1.5f)
            {
                const auto hz = 20.0 * std::pow (1000.0, (double) ((x - graph.getX()) / graph.getWidth()));
                double db = 0.0;
                for (size_t i = 0; i < designs.size(); ++i)
                    if (settings.bands[i].isActive() && settings.bands[i].placement == eq::Placement::stereo)
                        db += eq::responseDb (designs[i], hz, rate);
                if (x <= graph.getX())
                    curve.startNewSubPath (x, yFor (db));
                else
                    curve.lineTo (x, yFor (db));
            }
            g.setColour (juce::Colours::white.withAlpha (settings.on ? 0.95f : 0.4f));
            g.strokePath (curve, juce::PathStrokeType (1.6f));
            int count = 0;
            for (const auto& b : settings.bands)
                if (b.used)
                {
                    ++count;
                    g.setColour (b.on ? EqBands::colourFor (b) : orange.withAlpha (0.3f));
                    g.fillEllipse (juce::Rectangle<float> (7.0f, 7.0f).withCentre ({ xForFrequency (graph, b.frequency),
                                                                                   yFor (eq::usesGain (b.shape) ? b.gainDb : 0.0) }));
                }

            content.removeFromLeft (content.getWidth() * 0.08f);
            const auto h = content.getHeight() * 0.36f;
            const auto end = drawNumber (g, juce::String (count), content.getTopLeft(), h);
            line (g, "BANDS", { end + 4.0f, content.getY() + h * 0.45f, content.getRight() - end, h * 0.55f }, h * 0.32f);
            column (g, content.withTrimmedTop (h + h * 0.25f),
                    { "OUT " + textOf (p, eqOutput), "SCALE " + textOf (p, eqGainScale) }, h * 0.33f);
        };
        s.footTitle = "AUTO GAIN";
        s.footText = [&p]
        {
            if (valueOf (p, eqAutoGain) < 0.5f)
                return juce::String ("OFF");
            const auto db = p.getEqAutoGainDb();
            return (db > 0.05 ? "+" : "") + juce::String (db, 1) + " dB";
        };
        s.onEdit = [actions] { actions.openPage (0); };
    }

    //==========================================================================
    // DOMINION
    {
        auto& s = specs[1];
        s.number = 2;
        s.name = "DOMINION";
        s.kind = "RESONANCE SUPPRESSOR";
        s.series = "PR7-K SERIES  SOFT / HARD";
        s.onParameterIds = { domOn };
        s.powerTooltip = "DOMINION on or off. Click POWER (the word) or EDIT for its page";
        s.keys[0] = { "HARD", "HARD: turns down what's loud, at any frequency; off (SOFT): what sticks out of the sound around it",
                      [&p] { return valueOf (p, domMode) > 0.5f; }, [&p] { toggle (p, domMode); } };
        s.keys[1] = { "M/S", "Works on the middle and sides (lit) or on left and right",
                      [&p] { return valueOf (p, domStereo) > 0.5f; }, [&p] { toggle (p, domStereo); } };
        s.keys[2] = { "DELTA", "Hear only what it takes away",
                      [&p] { return valueOf (p, domDelta) > 0.5f; }, [&p] { toggle (p, domDelta); } };
        s.knobs = { RackUnit::Knob { domDepth, "DEPTH" }, RackUnit::Knob { domDetail, "DETAIL" } };
        s.ladderTitle = "CUT";
        s.ladderMarks = { 12.0f, 6.0f, 3.0f, 1.0f, 0.5f };
        s.ladderLabels = { "12", "6", "3", "1", ".5" };
        const auto deepest = [&p]
        {
            const auto& d = p.getDominion();
            float most = 0.0f;
            for (int f = 0; f < d.getNumFilters(); ++f)
                most = juce::jmax (most, d.getReductionDb (0, f), d.getReductionDb (1, f));
            return most;
        };
        s.ladderReading = [&p, deepest] { return valueOf (p, domOn) > 0.5f ? deepest() : -100.0f; };
        s.paintReadout = [&p, deepest] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.035f, glass.getHeight() * 0.12f);
            auto graph = content.removeFromLeft (content.getWidth() * 0.62f);
            const auto& d = p.getDominion();
            const auto top = graph.getY() + graph.getHeight() * 0.25f;
            const auto depthFor = [&] (float db) { return top + juce::jlimit (0.0f, 12.0f, db) / 12.0f * (graph.getBottom() - top); };
            juce::Path cut;
            cut.startNewSubPath (graph.getX(), top);
            for (int f = 0; f < d.getNumFilters(); ++f)
                cut.lineTo (xForFrequency (graph, d.getFrequency (f)), depthFor (juce::jmax (d.getReductionDb (0, f), d.getReductionDb (1, f))));
            cut.lineTo (graph.getRight(), top);
            cut.closeSubPath();
            g.setGradientFill (ParagonLookAndFeel::menuHighlight (graph));
            g.fillPath (cut);
            g.setColour (juce::Colours::white.withAlpha (0.85f));
            g.drawHorizontalLine (juce::roundToInt (top), graph.getX(), graph.getRight());

            content.removeFromLeft (content.getWidth() * 0.08f);
            const auto h = content.getHeight() * 0.36f;
            drawNumber (g, juce::String (valueOf (p, domDepth), 1), content.getTopLeft(), h);
            column (g, content.withTrimmedTop (h + h * 0.25f),
                    { "DEPTH   " + textOf (p, domMode).toUpperCase() + " MODE", "CUT -" + juce::String (deepest(), 1) + " dB" }, h * 0.33f);
        };
        s.footTitle = "PRESET";
        s.footText = [&p] { return p.getDominionPresetName() + (p.isDominionPresetModified() ? " *" : ""); };   // * as on its page: changed since
        s.onEdit = [actions] { actions.openPage (1); };
    }

    //==========================================================================
    // CONSTRICTOR
    {
        auto& s = specs[2];
        s.number = 3;
        s.name = "CONSTRICTOR";
        s.kind = "COMPRESSOR  6 BANDS";
        s.series = "PR7-K SERIES  VCA OPTO FET";
        s.onParameterIds = { compOn };
        s.powerTooltip = "CONSTRICTOR on or off. Click POWER (the word) or EDIT for its page";
        const auto character = [&p] (int which) { return [&p, which] { return juce::roundToInt (valueOf (p, compCharacter)) == which; }; };
        const auto choose = [&p] (int which) { return [&p, which] { setValue (p, compCharacter, (float) which); }; };
        s.keys[0] = { "VCA", "The full band's character: clean and precise", character (0), choose (0) };
        s.keys[1] = { "OPTO", "The full band's character: slower and smooth", character (1), choose (1) };
        s.keys[2] = { "FET", "The full band's character: fast, with a little grit", character (2), choose (2) };
        s.knobs = { RackUnit::Knob { compThreshold, "THRESHOLD" }, RackUnit::Knob { compRatio, "RATIO" } };
        s.ladderTitle = "GR";
        s.ladderMarks = { 20.0f, 10.0f, 6.0f, 3.0f, 1.0f };
        s.ladderLabels = { "20", "10", "6", "3", "1" };
        const auto reduction = [&p]
        {
            // The full band's gain reduction, or the deepest a band is turning its part down.
            auto most = juce::jmax (p.getCompressorReductionDb (0), p.getCompressorReductionDb (1));
            const auto bands = p.getMultibandSettings();
            for (int band = 0; band < effects::multiband::maxBands; ++band)
                if (bands.bands[(size_t) band].used)
                    most = juce::jmax (most, -p.getMultibandReading (band).changeDb);
            return most;
        };
        s.ladderReading = [&p, reduction] { return valueOf (p, compOn) > 0.5f ? reduction() : -100.0f; };
        s.paintReadout = [&p, reduction] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.55f);
            const auto gr = valueOf (p, compOn) > 0.5f ? reduction() : 0.0f;
            const auto h = left.getHeight() * 0.56f;
            const auto end = drawNumber (g, "-" + juce::String (gr, 1), left.getTopLeft(), h);
            line (g, "dB GR", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            bar (g, left.withTop (left.getBottom() - left.getHeight() * 0.14f).withTrimmedRight (left.getWidth() * 0.08f), gr / 12.0f);

            int bands = 0;
            for (const auto& b : p.getMultibandSettings().bands)
                bands += b.used ? 1 : 0;
            column (g, content, { "THRESH " + textOf (p, compThreshold), "RATIO " + textOf (p, compRatio),
                                  textOf (p, compCharacter).toUpperCase() + "  " + juce::String (bands) + (bands == 1 ? " BAND" : " BANDS"),
                                  juce::String ("LOOK-AHEAD ") + (valueOf (p, mbLookahead) > 0.5f ? "ON" : "OFF") },
                    content.getHeight() * 0.16f);
        };
        s.footTitle = "PRESET";
        s.footText = [&p] { return p.getCompPresetName() + (p.isCompPresetModified() ? " *" : ""); };
        s.onEdit = [actions] { actions.openPage (2); };
    }

    //==========================================================================
    // LIMITER
    {
        auto& s = specs[3];
        s.number = 4;
        s.name = "LIMITER";
        s.kind = "TRUE PEAK LIMITER";
        s.series = "PR7-K SERIES  LOUDNESS";
        s.onParameterIds = { limitOn };
        s.powerTooltip = "The LIMITER on or off. Click POWER (the word) or EDIT for its page";
        s.keys[0] = { "TRUE PEAK", "Keeps the peaks between the samples under the ceiling too",
                      [&p] { return valueOf (p, limitTruePeak) > 0.5f; }, [&p] { toggle (p, limitTruePeak); } };
        s.keys[1] = { "UNITY", "Hear it at the level it came in",
                      [&p] { return valueOf (p, limitUnity) > 0.5f; }, [&p] { toggle (p, limitUnity); } };
        s.keys[2] = { "DELTA", "Hear only what it takes away",
                      [&p] { return valueOf (p, limitDelta) > 0.5f; }, [&p] { toggle (p, limitDelta); } };
        s.knobs = { RackUnit::Knob { limitGain, "GAIN" }, RackUnit::Knob { limitCeiling, "OUTPUT" } };
        s.ladderTitle = "OUT";
        s.ladderMarks = { 0.0f, -3.0f, -6.0f, -12.0f, -24.0f };
        s.ladderLabels = { "0", "-3", "-6", "-12", "-24" };
        s.ladderReading = [&p] { return valueOf (p, limitOn) > 0.5f ? p.getLimiter().getOutputPeakDb() : -100.0f; };
        auto heldPeak = std::make_shared<std::pair<float, double>> (-100.0f, 0.0);   // the true peak shown, and when it was set
        s.paintReadout = [&p, heldPeak] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.12f);
            auto& limiter = p.getLimiter();
            const auto on = valueOf (p, limitOn) > 0.5f;
            // The true peak, held for two seconds so it can be read.
            const auto now = juce::Time::getMillisecondCounterHiRes();
            if (const auto peak = on ? limiter.getOutputTruePeakDb() : -100.0f; peak >= heldPeak->first || now - heldPeak->second > 2000.0)
                *heldPeak = { peak, now };
            const auto integrated = limiter.getLoudness().getIntegrated();

            const auto h = content.getHeight() * 0.4f;
            const auto label = content.getHeight() * 0.13f;
            auto first = content.removeFromLeft (content.getWidth() * 0.36f);
            line (g, "TRUE PEAK", first.withHeight (label * 1.4f), label);
            drawNumber (g, heldPeak->first > -99.0f ? juce::String (heldPeak->first, 1) : juce::String ("--"), first.getTopLeft().translated (0.0f, label * 1.5f), h);
            auto second = content.removeFromLeft (content.getWidth() * 0.6f);
            line (g, "INTEGRATED", second.withHeight (label * 1.4f), label);
            drawNumber (g, integrated > effects::LoudnessMeter::silent + 1.0f ? juce::String (integrated, 1) : juce::String ("--"),
                        second.getTopLeft().translated (0.0f, label * 1.5f), h);
            column (g, content, { textOf (p, limitMode).toUpperCase(), "LOOK " + textOf (p, limitLookahead), "OVERSAMPLE " + textOf (p, limitOversampling).toUpperCase() },
                    label);
            const auto reduction = on ? juce::jmax (limiter.getReductionDb (0), limiter.getReductionDb (1)) : 0.0f;
            bar (g, glass.reduced (glass.getWidth() * 0.045f, 0.0f).withTop (glass.getBottom() - glass.getHeight() * 0.18f).withHeight (glass.getHeight() * 0.06f),
                 reduction / 12.0f);
        };
        s.footTitle = "STYLE";
        s.footText = [&p] { return textOf (p, limitMode); };
        s.onEdit = [actions] { actions.openPage (3); };
    }
    return specs;
}

//==============================================================================
std::array<RackUnit::Spec, 2> makeSendSpecs (ParagonX1AudioProcessor& p, std::function<void (int)> openPage)
{
    using namespace ParamIDs;
    std::array<RackUnit::Spec, 2> specs;

    // DELAY (PR7-G's): the echo time in big digits, its type, feedback and PING-PONG.
    {
        auto& s = specs[0];
        s.number = 1;
        s.name = "DELAY";
        s.kind = "STEREO DELAY  8 TYPES";
        s.series = "PR7-K SERIES  SEND 1";
        s.onParameterIds = { delayOn };
        s.powerTooltip = "The DELAY on or off (each oscillator's DELAY send feeds it). Click POWER (the word) or EDIT for its page";
        auto lastSync = std::make_shared<float> (3.0f);   // SYNC's note when it's switched back on (1/4 to start)
        s.keys[0] = { "PING-PONG", "The echoes bounce left, right, left...",
                      [&p] { return valueOf (p, delayPingPong) > 0.5f; }, [&p] { toggle (p, delayPingPong); } };
        s.keys[1] = { "SYNC", "The echo time in notes at the song's tempo (lit), or in milliseconds",
                      [&p] { return valueOf (p, delaySync) > 0.5f; },
                      [&p, lastSync]
                      {
                          if (const auto now = valueOf (p, delaySync); now > 0.5f)
                          {
                              *lastSync = now;
                              setValue (p, delaySync, 0.0f);
                          }
                          else
                              setValue (p, delaySync, *lastSync);
                      } };
        s.keys[2] = { "DUCK", "Tucks the echoes under what you play, swelling back in the gaps (half way; set it on the page)",
                      [&p] { return valueOf (p, delayDuck) > 0.01f; }, [&p] { setValue (p, delayDuck, valueOf (p, delayDuck) > 0.01f ? 0.0f : 0.5f); } };
        s.knobs = { RackUnit::Knob { delayFeedback, "FEEDBACK" }, RackUnit::Knob { delayMix, "MIX" } };
        s.ladderTitle = "RET";
        s.ladderMarks = { -3.0f, -9.0f, -18.0f, -30.0f, -48.0f };
        s.ladderLabels = { "-3", "-9", "-18", "-30", "-48" };
        s.ladderReading = [&p] { return p.getReturnPeakDb (0); };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.55f);
            const auto synced = valueOf (p, delaySync) > 0.5f;
            const auto ms = effects::Delay::delaySeconds (p.getDelaySettings(), juce::jmax (1.0, p.getHostBpm())) * 1000.0f;
            const auto h = left.getHeight() * 0.56f;
            const auto end = drawNumber (g, juce::String (juce::roundToInt (ms)), left.getTopLeft(), h);
            line (g, "ms", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            line (g, synced ? textOf (p, delaySync) + " AT " + juce::String (p.getHostBpm(), 0) + " BPM" : juce::String ("FREE"),
                  left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { textOf (p, delayType).toUpperCase(), "FEEDBACK " + textOf (p, delayFeedback),
                                  juce::String (valueOf (p, delayPingPong) > 0.5f ? "PING-PONG" : "STEREO"),
                                  "> REVERB " + textOf (p, delayToReverb) },
                    content.getHeight() * 0.16f);
        };
        s.footTitle = "TYPE";
        s.footText = [&p] { return textOf (p, delayType); };
        s.onEdit = [openPage] { openPage (0); };
    }

    // REVERB (PR7-G's): how long its tail lasts in big digits, its type, size and pre-delay.
    {
        auto& s = specs[1];
        s.number = 2;
        s.name = "REVERB";
        s.kind = "STEREO REVERB  8 TYPES";
        s.series = "PR7-K SERIES  SEND 2";
        s.onParameterIds = { reverbOn };
        s.powerTooltip = "The REVERB on or off (each oscillator's REVERB send feeds it). Click POWER (the word) or EDIT for its page";
        const auto typeKey = [&p] (effects::Reverb::Type type, const char* tip)
        {
            return RackUnit::Key { effects::Reverb::typeNames[(int) type].toUpperCase(), tip,
                                   [&p, type] { return juce::roundToInt (valueOf (p, reverbType)) == (int) type; },
                                   [&p, type] { setValue (p, reverbType, (float) (int) type); } };
        };
        s.keys[0] = typeKey (effects::Reverb::Type::room, "A small room: close reflections, a short tail");
        s.keys[1] = typeKey (effects::Reverb::Type::hall, "A concert hall: a gap, then a long, smooth tail");
        s.keys[2] = typeKey (effects::Reverb::Type::plate, "A studio plate: dense and bright from the start");
        s.knobs = { RackUnit::Knob { reverbSize, "SIZE" }, RackUnit::Knob { reverbMix, "MIX" } };
        s.ladderTitle = "RET";
        s.ladderMarks = { -3.0f, -9.0f, -18.0f, -30.0f, -48.0f };
        s.ladderLabels = { "-3", "-9", "-18", "-30", "-48" };
        s.ladderReading = [&p] { return p.getReturnPeakDb (1); };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.55f);
            const auto settings = p.getReverbSettings();
            const auto seconds = effects::Reverb::decaySeconds (settings.type, settings.size);
            const auto h = left.getHeight() * 0.56f;
            const auto end = drawNumber (g, juce::String (seconds, seconds < 10.0f ? 1 : 0), left.getTopLeft(), h);
            line (g, "s", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            line (g, "TAIL TO -60 dB", left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { textOf (p, reverbType).toUpperCase(), "SIZE " + textOf (p, reverbSize),
                                  "PRE-DELAY " + textOf (p, reverbPreDelay), "TONE " + textOf (p, reverbTone) },
                    content.getHeight() * 0.16f);
        };
        s.footTitle = "TYPE";
        s.footText = [&p] { return textOf (p, reverbType); };
        s.onEdit = [openPage] { openPage (1); };
    }
    return specs;
}

//==============================================================================
namespace
{
    // A MOD block's unit (stage 7c; a bus's MOD, 7d): the LFO's rate in big digits, the type's own settings beside
    // it, and the ladder following the sweep.
    RackUnit::Spec makeModSpec (ParagonX1AudioProcessor& p, const ParamIDs::ModIds& ids, int number, const juce::String& name,
                                const juce::String& series, const juce::String& powerTooltip,
                                std::function<effects::Modulation::Settings()> settingsNow, std::function<float()> phaseNow,
                                std::function<void()> onEdit)
    {
        using Type = effects::Modulation::Type;
        RackUnit::Spec s;
        s.number = number;
        s.name = name;
        s.kind = "STEREO MODULATION  12 TYPES";
        s.series = series;
        s.onParameterIds = { ids.on };
        s.powerTooltip = powerTooltip;
        const juce::String typeId (ids.type), syncId (ids.sync);
        const auto step = [&p, typeId] (int by)
        {
            const auto count = effects::Modulation::typeNames.size();
            setValue (p, typeId, (float) ((juce::roundToInt (valueOf (p, typeId)) + by + count) % count));
        };
        s.keys[0] = { "< TYPE", "The type before this one", [] { return false; }, [step] { step (-1); } };
        s.keys[1] = { "TYPE >", "The next type", [] { return false; }, [step] { step (1); } };
        auto lastSync = std::make_shared<float> (3.0f);   // SYNC's note when it's switched back on (1/4 to start)
        s.keys[2] = { "SYNC", "The LFO in notes at the song's tempo (lit), or at RATE",
                      [&p, syncId] { return valueOf (p, syncId) > 0.5f; },
                      [&p, syncId, lastSync]
                      {
                          if (const auto now = valueOf (p, syncId); now > 0.5f)
                          {
                              *lastSync = now;
                              setValue (p, syncId, 0.0f);
                          }
                          else
                              setValue (p, syncId, *lastSync);
                      } };
        s.knobs = { RackUnit::Knob { ids.rate, "RATE" }, RackUnit::Knob { ids.depth, "DEPTH" } };
        s.ladderTitle = "LFO";
        s.ladderMarks = { 0.8f, 0.4f, 0.0f, -0.4f, -0.8f };
        s.ladderLabels = { "+", "", "0", "", "-" };
        s.ladderReading = [settingsNow, phaseNow]
        {
            const auto settings = settingsNow();
            return settings.on ? effects::Modulation::sweepShape (settings.type, phaseNow(), settings) : -100.0f;
        };
        const ParamIDs::ModIds idsCopy = ids;
        s.paintReadout = [&p, idsCopy, settingsNow] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            const auto& ids = idsCopy;
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto settings = settingsNow();
            const auto h = left.getHeight() * 0.56f;
            const auto end = drawNumber (g, juce::String (settings.rateHz, settings.rateHz < 1.0f ? 2 : 1), left.getTopLeft(), h);
            line (g, "Hz", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            line (g, valueOf (p, ids.sync) > 0.5f ? textOf (p, ids.sync) + " AT " + juce::String (p.getHostBpm(), 0) + " BPM" : juce::String ("FREE"),
                  left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            juce::StringArray rows { textOf (p, ids.type).toUpperCase() };
            switch (settings.type)
            {
                case Type::chorus:   rows.add ("DEPTH " + textOf (p, ids.depth)); rows.add ("E.LEVEL " + textOf (p, ids.mix));
                                     rows.add ("EQ " + textOf (p, ids.eq).toUpperCase() + (settings.stereoOutputs ? "  STEREO" : "  MONO")); break;
                case Type::flanger:  rows.add ("DEPTH " + textOf (p, ids.depth)); rows.add ("MANUAL " + textOf (p, ids.manual));
                                     rows.add ("RES " + textOf (p, ids.res)); break;
                case Type::phaser:   rows.add ("CIRCUIT " + textOf (p, ids.hadron).toUpperCase()); break;
                case Type::tremolo:  rows.add ("DEPTH " + textOf (p, ids.depth)); rows.add ("WAVE " + textOf (p, ids.wave)); break;
                case Type::carbonite:
                case Type::vibrato:
                case Type::harmonicTremolo:
                case Type::autoPan:  rows.add ("DEPTH " + textOf (p, ids.depth)); break;
                case Type::dimension:
                case Type::uniVibe:
                case Type::rotary:
                case Type::doubler:  rows.add ("DEPTH " + textOf (p, ids.depth)); rows.add ("MIX " + textOf (p, ids.mix)); break;
            }
            column (g, content, rows, content.getHeight() * 0.16f);
        };
        s.footTitle = "TYPE";
        s.footText = [&p, typeId] { return textOf (p, typeId); };
        s.onEdit = std::move (onEdit);
        return s;
    }

    // A LO-FI's unit: AMOUNT in big digits, the band it lets through (or the bitcrusher's bits), a level on the
    // ladder. `id` gives its parameter IDs from the whole sound's names ("lofiOn"...).
    RackUnit::Spec makeLoFiSpec (ParagonX1AudioProcessor& p, std::function<juce::String (const char*)> id, int number,
                                 const juce::String& series, std::function<effects::LoFi::Settings()> settingsNow,
                                 juce::String ladderTitle, std::function<float()> ladderDb, std::function<void()> onEdit)
    {
        using LoFiType = effects::LoFi::Type;
        RackUnit::Spec s;
        s.number = number;
        s.name = "LO-FI";
        s.kind = "STEREO LO-FI  5 TYPES";
        s.series = series;
        s.onParameterIds = { id ("lofiOn") };
        s.powerTooltip = "LO-FI on or off: through a phone, a radio, a megaphone, a cassette or a bitcrusher. Click POWER (the word) or EDIT for its page";
        const auto typeId = id ("lofiType");
        const auto typeKey = [&p, typeId] (LoFiType type, const char* tip)
        {
            return RackUnit::Key { effects::LoFi::typeNames[(int) type].toUpperCase(), tip,
                                   [&p, typeId, type] { return juce::roundToInt (valueOf (p, typeId)) == (int) type; },
                                   [&p, typeId, type] { setValue (p, typeId, (float) (int) type); } };
        };
        s.keys[0] = typeKey (LoFiType::telephone, "A phone line: only the voice band gets through");
        s.keys[1] = typeKey (LoFiType::cassette, "A worn tape: wobbling pitch, a dull top end, saturation and hiss");
        s.keys[2] = typeKey (LoFiType::bitcrusher, "Fewer bits and a lower sample rate: early samplers and games");
        s.knobs = { RackUnit::Knob { id ("lofiAmount"), "AMOUNT" }, RackUnit::Knob { id ("lofiMix"), "MIX" } };
        s.ladderTitle = std::move (ladderTitle);
        s.ladderMarks = { -3.0f, -9.0f, -18.0f, -30.0f, -48.0f };
        s.ladderLabels = { "-3", "-9", "-18", "-30", "-48" };
        s.ladderReading = std::move (ladderDb);
        s.paintReadout = [&p, id, settingsNow] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto settings = settingsNow();
            const auto h = left.getHeight() * 0.56f;
            drawNumber (g, juce::String (settings.amount, 1), left.getTopLeft(), h);
            line (g, "AMOUNT", left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            juce::StringArray rows { textOf (p, id ("lofiType")).toUpperCase() };
            const auto sampleRate = p.getSampleRate() > 0.0 ? p.getSampleRate() : 48000.0;
            if (settings.type == LoFiType::bitcrusher)
                rows.add (juce::String (effects::LoFi::crusherBits (settings.amount), 1) + " BITS  1/"
                          + juce::String (effects::LoFi::crusherHold (settings.amount, sampleRate)) + " RATE");
            else
            {
                const auto band = effects::LoFi::bandFor (settings.type, settings.amount, sampleRate);
                const auto hz = [] (float f) { return f < 1000.0f ? juce::String (juce::roundToInt (f)) : juce::String (f / 1000.0f, 1) + "k"; };
                rows.add (hz (band.lowHz) + " - " + hz (band.highHz) + " Hz");
            }
            rows.add ("NOISE " + textOf (p, id ("lofiNoise")));
            rows.add ("MIX " + textOf (p, id ("lofiMix")) + "  " + textOf (p, id ("lofiLevel")));
            column (g, content, rows, content.getHeight() * 0.16f);
        };
        s.footTitle = "TYPE";
        s.footText = [&p, typeId] { return textOf (p, typeId); };
        s.onEdit = std::move (onEdit);
        return s;
    }

    // "lofiOn" -> "ins1LofiOn"...: a bus's name for one of the whole sound's settings ("drive..." and "glitch..." too).
    juce::String busId (int bus, const char* wholeName)
    {
        juce::String name (wholeName);
        return ParamIDs::ins (bus, (name.substring (0, 1).toUpperCase() + name.substring (1)).toRawUTF8());
    }
}

const juce::StringArray& signatureNames()
{
    static const juce::StringArray names { "ECHOES", "CRACKLE", "DOWNPOUR", "SIROCCO", "INFERNAL", "AFTERGLOW", "LIGHTTRAIL", "BLACKHOLE", "DILATION", "REMNANT", "PROXIMITY", "HAZE", "SPECTRE", "LEVIATHAN", "NUCLEARSPRING", "BLOOM", "LEGION", "OVERCHARGE", "AFTERMATH", "SUBMERGE", "LOCKSTEP", "COLOSSUS", "CANYON", "JACK-IN", "SWEEP", "REDLINE", "FREEZE TAG", "CROSSROADS", "GEARWORKS", "RAGTIME", "SORT", "WOBBLE", "RUNNER", "PRESS", "POLYMETER", "ORNAMENT", "TRANCE GATE", "TALKBACK", "CARTRIDGE", "SCRATCH", "FLIP", "RELENTLESS", "CLOSING IN", "BLOODRUSH", "DUST", "SEVEN SEALS", "SIDEKICK", "WAR DRUMS", "ICE AND FIRE", "ZERO G", "RESLEEVE" };   // never reorder (0.86.0: HYPERJUMP took LIGHTSPEED's place; 1.16.0: HYPERJUMP and NAVICOMPUTER removed; none of this is saved)
    return names;
}

bool signatureOn (ParagonX1AudioProcessor& p, int signature)
{
    const char* ids[] = { ParamIDs::echoOn, ParamIDs::crackleOn, ParamIDs::downpourOn, ParamIDs::siroccoOn, ParamIDs::infernalOn, ParamIDs::afterglowOn, ParamIDs::trailOn, ParamIDs::blackholeOn, ParamIDs::dilationOn, ParamIDs::remnantOn, ParamIDs::proximityOn, ParamIDs::hazeOn, ParamIDs::spectreOn, ParamIDs::leviathanOn, ParamIDs::springOn, ParamIDs::bloomOn, ParamIDs::legionOn, ParamIDs::overchargeOn, ParamIDs::aftermathOn, ParamIDs::submergeOn, ParamIDs::lockstepOn, ParamIDs::colossusOn, ParamIDs::canyonOn, ParamIDs::jackinOn, ParamIDs::sweepOn, ParamIDs::redlineOn, ParamIDs::freezeOn, ParamIDs::crossOn, ParamIDs::gearOn, ParamIDs::ragtimeOn, ParamIDs::sortOn, ParamIDs::wobbleOn, ParamIDs::runnerOn, ParamIDs::pressOn, ParamIDs::polyOn, ParamIDs::ornOn, ParamIDs::tgOn, ParamIDs::talkOn, ParamIDs::cartOn, ParamIDs::scratchOn, ParamIDs::flipOn, ParamIDs::relentlessOn, ParamIDs::closeOn, ParamIDs::rushOn, ParamIDs::dustOn, ParamIDs::sealsOn, ParamIDs::kickOn, ParamIDs::warOn, ParamIDs::icefireOn, ParamIDs::zerogOn, ParamIDs::resleeveOn };
    return signature >= 0 && signature < (int) std::size (ids) && valueOf (p, ids[signature]) > 0.5f;
}

std::array<RackUnit::Spec, 54> makeModFxSpecs (ParagonX1AudioProcessor& p, std::function<void (int)> openPage, std::function<void()> chooseSignature)
{
    std::array<RackUnit::Spec, 54> specs;
    for (int which = 0; which < 2; ++which)
        specs[(size_t) which] = makeModSpec (p, which == 0 ? ParamIDs::modIds : ParamIDs::mod2Ids, which + 1, which == 0 ? "MOD" : "MOD 2",
                                             "PR7-K SERIES  INSERT " + juce::String (which + 1),
                                             juce::String (which == 0 ? "MOD" : "MOD 2") + " on or off (on everything, after the sends come back"
                                                 + (which == 0 ? "" : " and after MOD") + "). Click POWER (the word) or EDIT for its page",
                                             [&p, which] { return p.getModSettings (which); },
                                             [&p, which] { return p.getModSweepPhase (which); },
                                             [openPage, which] { openPage (which); });
    specs[2] = makeLoFiSpec (p, [] (const char* name) { return juce::String (name); }, 3, "PR7-K SERIES  INSERT 3",
                             [&p] { return p.getLoFiSettings(); }, "OUT", [&p] { return p.getLoFiPeakDb(); }, [openPage] { openPage (2); });
    specs[2].powerTooltip = "LO-FI on or off: the whole sound, echoes and all, through a phone, a radio, a megaphone, a cassette or a bitcrusher. "
                            "Click POWER (the word) or EDIT for its page";

    // ECHOES (0.53.0): DISTANCE in big digits (beats), the mode and its settings beside it; the ladder what's coming back.
    {
        using Mode = effects::Echoes::Mode;
        auto& s = specs[3];
        s.number = 4;
        s.name = "ECHOES";
        s.kind = "THE PAST UNDER THE PRESENT  4 MODES";
        s.series = "PR7-K SERIES  INSERT 4";
        s.onParameterIds = { ParamIDs::echoOn };
        s.powerTooltip = "ECHOES on or off: what you played comes back from the past, in time with your song. Click POWER (the word) or EDIT for its page";
        // The keys pick REVERSE, TAPE or LOOP; the lit one again goes back to ECHO.
        const auto modeKey = [&p] (Mode mode, const char* tip)
        {
            return RackUnit::Key { effects::Echoes::modeNames[(int) mode].toUpperCase(), tip,
                                   [&p, mode] { return juce::roundToInt (valueOf (p, ParamIDs::echoMode)) == (int) mode; },
                                   [&p, mode]
                                   {
                                       const auto lit = juce::roundToInt (valueOf (p, ParamIDs::echoMode)) == (int) mode;
                                       setValue (p, ParamIDs::echoMode, (float) (int) (lit ? Mode::echo : mode));
                                   } };
        };
        s.keys[0] = modeKey (Mode::reverse, "REVERSE: each stretch comes back backwards while the next plays (again for ECHO)");
        s.keys[1] = modeKey (Mode::tape, "TAPE: each stretch comes back at half speed, an octave down (again for ECHO)");
        s.keys[2] = modeKey (Mode::loop, "LOOP: a stretch is caught and repeated while you play on (again for ECHO)");
        s.knobs = { RackUnit::Knob { ParamIDs::echoMix, "MIX" }, RackUnit::Knob { ParamIDs::echoFeedback, "FEEDBACK" } };
        s.ladderTitle = "PAST";
        s.ladderMarks = { -3.0f, -9.0f, -18.0f, -30.0f, -48.0f };
        s.ladderLabels = { "-3", "-9", "-18", "-30", "-48" };
        s.ladderReading = [&p] { return p.getEchoesPeakDb(); };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto settings = p.getEchoesSettings();
            const auto beats = effects::Echoes::distanceBeats[(size_t) juce::jlimit (0, (int) std::size (effects::Echoes::distanceBeats) - 1, settings.distance)];
            const auto h = left.getHeight() * 0.56f;
            const auto end = drawNumber (g, juce::String (juce::roundToInt (beats)), left.getTopLeft(), h);
            line (g, beats == 1.0f ? "BEAT" : "BEATS", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            line (g, "BACK AT " + juce::String (p.getHostBpm(), 0) + " BPM", left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { textOf (p, ParamIDs::echoMode).toUpperCase(),
                                  (settings.mode == Mode::loop ? "REPEATS " : "FEEDBACK ") + textOf (p, ParamIDs::echoFeedback),
                                  "AGE " + textOf (p, ParamIDs::echoAge), "MIX " + textOf (p, ParamIDs::echoMix) },
                    content.getHeight() * 0.16f);
        };
        s.footTitle = "MODE";
        s.footText = [&p] { return textOf (p, ParamIDs::echoMode); };
        s.onEdit = [openPage] { openPage (3); };
    }

    // CRACKLE (0.56.0): the clicks counted in the last second in big digits, like a counter; the keys pick a density.
    {
        auto& s = specs[4];
        s.number = 5;
        s.name = "CRACKLE";
        s.kind = "RANDOM CLICKS  A COUNTER'S CRACKLE";
        s.series = "PR7-K SERIES  INSERT 5";
        s.onParameterIds = { ParamIDs::crackleOn };
        s.powerTooltip = "CRACKLE on or off: a radiation counter's random clicks, added to the sound. Click POWER (the word) or EDIT for its page";
        const auto rateKey = [&p] (const char* name, float rate, const char* tip)
        {
            return RackUnit::Key { name, tip,
                                   [&p, rate]
                                   {
                                       const auto now = valueOf (p, ParamIDs::crackleRate);
                                       return now > rate * 0.7f && now < rate * 1.4f;
                                   },
                                   [&p, rate] { setValue (p, ParamIDs::crackleRate, rate); } };
        };
        s.keys[0] = rateKey ("SPARSE", 4.0f, "SPARSE: about 4 clicks a second");
        s.keys[1] = rateKey ("STEADY", 40.0f, "STEADY: about 40 clicks a second");
        s.keys[2] = rateKey ("STORM", 600.0f, "STORM: about 600 clicks a second, a roar");
        s.knobs = { RackUnit::Knob { ParamIDs::crackleRate, "RATE" }, RackUnit::Knob { ParamIDs::crackleLevel, "LEVEL" } };
        // The ladder: how fast it's clicking (10 x log10 of the clicks a second: 1, 10, 30, 100, 1000).
        s.ladderTitle = "COUNT";
        s.ladderMarks = { 30.0f, 20.0f, 14.8f, 10.0f, 0.0f };
        s.ladderLabels = { "1K", "100", "30", "10", "1" };
        s.ladderReading = [&p]
        {
            const auto rate = p.getCrackle().getRecentRate();
            return rate > 0.0f ? 10.0f * std::log10 (rate) : -100.0f;
        };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto end = drawNumber (g, juce::String (juce::roundToInt (p.getCrackle().getRecentRate())), left.getTopLeft(), h);
            line (g, "CPS", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            line (g, "CLICKS IN THE LAST SECOND", left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "RATE " + textOf (p, ParamIDs::crackleRate), "CLUSTER " + textOf (p, ParamIDs::crackleCluster),
                                  "TONE " + textOf (p, ParamIDs::crackleTone), "FOLLOW " + textOf (p, ParamIDs::crackleFollow) },
                    content.getHeight() * 0.16f);
        };
        s.footTitle = "LEVEL";
        s.footText = [&p] { return textOf (p, ParamIDs::crackleLevel); };
        s.onEdit = [openPage] { openPage (4); };
    }

    // DOWNPOUR (0.57.0): the drops a second in big digits, the last drop's note; the keys how hard it rains; the
    // ladder how thick the patter is.
    {
        auto& s = specs[5];
        s.number = 6;
        s.name = "DOWNPOUR";
        s.kind = "RAIN ON THE GLASS  DROPS ON YOUR NOTES";
        s.series = "PR7-K SERIES  INSERT 6";
        s.onParameterIds = { ParamIDs::downpourOn };
        s.powerTooltip = "DOWNPOUR on or off: rain on the glass, its drops ringing on the notes you play. Click POWER (the word) or EDIT for its page";
        const auto rainKey = [&p] (const char* name, float rain, const char* tip)
        {
            return RackUnit::Key { name, tip,
                                   [&p, rain] { return std::abs (valueOf (p, ParamIDs::downpourRain) - rain) < 0.08f; },
                                   [&p, rain] { setValue (p, ParamIDs::downpourRain, rain); } };
        };
        s.keys[0] = rainKey ("DRIZZLE", 0.25f, "DRIZZLE: a few spots on the glass");
        s.keys[1] = rainKey ("RAIN", 0.55f, "RAIN: steady rain");
        s.keys[2] = rainKey ("STORM", 0.9f, "STORM: a downpour");
        s.knobs = { RackUnit::Knob { ParamIDs::downpourRain, "RAIN" }, RackUnit::Knob { ParamIDs::downpourLevel, "LEVEL" } };
        // The ladder: the patter (10 x log10 of the taps a second: 40 to 4000).
        s.ladderTitle = "PATTER";
        s.ladderMarks = { 36.0f, 30.0f, 24.8f, 20.0f, 16.0f };
        s.ladderLabels = { "4K", "1K", "300", "100", "40" };
        s.ladderReading = [&p]
        {
            const auto rate = p.getDownpour().getCurrentPatterRate();
            return rate > 0.0f ? 10.0f * std::log10 (rate) : -100.0f;
        };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto drops = p.getDownpour().getCurrentDropRate();
            const auto end = drawNumber (g, juce::String (drops, drops < 10.0f ? 1 : 0), left.getTopLeft(), h);
            line (g, "DPS", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            const auto last = p.getDownpour().getRecentDrops().back();
            line (g, last.sample >= 0 ? "LAST DROP " + DownpourDisplay::noteName (last.note) : juce::String ("DROPS ON YOUR NOTES"),
                  left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "RAIN " + textOf (p, ParamIDs::downpourRain), "DROPS " + textOf (p, ParamIDs::downpourDrops),
                                  "DISTANCE " + textOf (p, ParamIDs::downpourDistance), textOf (p, ParamIDs::downpourOctave) },
                    content.getHeight() * 0.16f);
        };
        s.footTitle = "LEVEL";
        s.footText = [&p] { return textOf (p, ParamIDs::downpourLevel); };
        s.onEdit = [openPage] { openPage (5); };
    }

    // SIROCCO (0.58.0): the answers sounding in big digits, the key and scale; the keys pick the interval.
    {
        auto& s = specs[6];
        s.name = "SIROCCO";
        s.kind = "ANSWERING HARMONY  IN THE SCALE";
        s.onParameterIds = { ParamIDs::siroccoOn };
        s.powerTooltip = "SIROCCO on or off: a harmony answering every note you play, kept to a scale. Click POWER (the word) or EDIT for its page";
        const auto intervalKey = [&p] (const char* name, int interval, const char* tip)
        {
            return RackUnit::Key { name, tip, [&p, interval] { return juce::roundToInt (valueOf (p, ParamIDs::siroccoInterval)) == interval; },
                                   [&p, interval] { setValue (p, ParamIDs::siroccoInterval, (float) interval); } };
        };
        s.keys[0] = intervalKey ("3RD", 0, "3RD ABOVE: each note answered a 3rd up in the scale");
        s.keys[1] = intervalKey ("5TH", 2, "5TH ABOVE: each note answered a 5th up in the scale");
        s.keys[2] = intervalKey ("OCTAVE", 4, "OCTAVE ABOVE");
        s.knobs = { RackUnit::Knob { ParamIDs::siroccoLevel, "LEVEL" }, RackUnit::Knob { ParamIDs::siroccoSpread, "SPREAD" } };
        const auto answersNow = [&p]
        {
            int count = 0;
            for (const auto f : p.getSoundingNoteFlags())
                count += (f & 2) != 0 ? 1 : 0;
            return count;
        };
        s.ladderTitle = "ANSWERS";
        s.ladderMarks = { 8.0f, 6.0f, 4.0f, 2.0f, 1.0f };
        s.ladderLabels = { "8", "6", "4", "2", "1" };
        s.ladderReading = [answersNow] { return (float) answersNow(); };
        s.paintReadout = [&p, answersNow] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto end = drawNumber (g, juce::String (answersNow()), left.getTopLeft(), h);
            line (g, "ANS", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            line (g, textOf (p, ParamIDs::siroccoKey) + " " + textOf (p, ParamIDs::siroccoScale).toUpperCase(),
                  left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { textOf (p, ParamIDs::siroccoInterval), "VOICES " + textOf (p, ParamIDs::siroccoVoices),
                                  "DELAY " + textOf (p, ParamIDs::siroccoDelay), "LEVEL " + textOf (p, ParamIDs::siroccoLevel) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (6); };
    }

    // INFERNAL (0.59.0): the drive in big digits, the split and the chains' blends; the keys set the character.
    {
        auto& s = specs[7];
        s.name = "INFERNAL";
        s.kind = "PARALLEL DESTRUCTION  FOUR CHAINS";
        s.onParameterIds = { ParamIDs::infernalOn };
        s.powerTooltip = "INFERNAL on or off: your sound through four chains of destruction at once. Click POWER (the word) or EDIT for its page";
        // The keys: three characters (FUZZ / AMP / NOISE to the fore), lit when that chain leads.
        const auto characterKey = [&p] (const char* name, const char* lead, const char* tip)
        {
            return RackUnit::Key { name, tip,
                                   [&p, lead]
                                   {
                                       const char* chains[] = { ParamIDs::infernalFuzz, ParamIDs::infernalAmp, ParamIDs::infernalNoise };
                                       for (const auto* c : chains)
                                           if (juce::String (c) != lead && valueOf (p, c) > valueOf (p, lead))
                                               return false;
                                       return valueOf (p, lead) > 0.0f;
                                   },
                                   [&p, lead]
                                   {
                                       for (const auto* c : { ParamIDs::infernalFuzz, ParamIDs::infernalAmp, ParamIDs::infernalNoise })
                                           setValue (p, c, juce::String (c) == lead ? 1.0f : 0.3f);
                                   } };
        };
        s.keys[0] = characterKey ("FUZZ", ParamIDs::infernalFuzz, "FUZZ to the fore: the buzzing riff");
        s.keys[1] = characterKey ("AMP", ParamIDs::infernalAmp, "AMP to the fore: the guitar-like lead");
        s.keys[2] = characterKey ("NOISE", ParamIDs::infernalNoise, "NOISE to the fore: the growl pitched to your notes");
        s.knobs = { RackUnit::Knob { ParamIDs::infernalDrive, "DRIVE" }, RackUnit::Knob { ParamIDs::infernalMix, "MIX" } };
        s.ladderTitle = "HEAT";
        s.ladderMarks = { 0.0f, -6.0f, -12.0f, -24.0f, -48.0f };
        s.ladderLabels = { "0", "-6", "-12", "-24", "-48" };
        s.ladderReading = [&p]
        {
            auto loudest = -100.0f;
            for (int k = 0; k < 4; ++k)
                loudest = juce::jmax (loudest, p.getInfernal().getChainDb (k));
            return loudest;
        };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto settings = p.getInfernalSettings();
            const auto end = drawNumber (g, juce::String (juce::roundToInt (42.0f * settings.drive)), left.getTopLeft(), h);
            line (g, "DB", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            line (g, "CLEAN UNDER " + textOf (p, ParamIDs::infernalTight), left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "FUZZ " + textOf (p, ParamIDs::infernalFuzz) + "  CRUSH " + textOf (p, ParamIDs::infernalCrush),
                                  "AMP " + textOf (p, ParamIDs::infernalAmp) + "  NOISE " + textOf (p, ParamIDs::infernalNoise),
                                  "FEEDBACK " + textOf (p, ParamIDs::infernalFeedback), "CAB " + textOf (p, ParamIDs::infernalCab) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (7); };
    }

    // AFTERGLOW (0.60.0): AGE in big digits as the cents it spreads the notes, DRIFT, ENSEMBLE and TAPE; the keys
    // pick a character: FRESH (a little), WORN (more), RELIC (all of it, the exaggerated end).
    {
        auto& s = specs[8];
        s.name = "AFTERGLOW";
        s.kind = "ANALOG VOICES  ENSEMBLE  TAPE";
        s.onParameterIds = { ParamIDs::afterglowOn };
        s.powerTooltip = "AFTERGLOW on or off: an old polysynth's glow, each note its own, then ensemble and tape. Click POWER (the word) or EDIT for its page";
        struct Character { const char* name; float age, drift, ensemble, tape; const char* tip; };
        static constexpr Character characters[] = {
            { "FRESH", 0.3f, 0.2f, 0.35f, 0.15f, "A young polysynth: the notes a little apart, a light ensemble" },
            { "WORN", 0.6f, 0.5f, 0.65f, 0.4f, "Well played: the notes clearly their own, a lush ensemble, some tape" },
            { "RELIC", 1.0f, 1.0f, 1.0f, 0.8f, "The exaggerated end: every note its own, swaying, a huge ensemble on worn tape" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& c = characters[k];
            s.keys[(size_t) k] = RackUnit::Key { c.name, c.tip,
                                                 [&p, c] { return std::abs (valueOf (p, ParamIDs::afterglowAge) - c.age) < 0.01f
                                                                  && std::abs (valueOf (p, ParamIDs::afterglowEnsemble) - c.ensemble) < 0.01f; },
                                                 [&p, c]
                                                 {
                                                     setValue (p, ParamIDs::afterglowAge, c.age);
                                                     setValue (p, ParamIDs::afterglowDrift, c.drift);
                                                     setValue (p, ParamIDs::afterglowEnsemble, c.ensemble);
                                                     setValue (p, ParamIDs::afterglowTape, c.tape);
                                                 } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::afterglowAge, "AGE" }, RackUnit::Knob { ParamIDs::afterglowEnsemble, "ENSEMBLE" } };
        s.ladderTitle = "GLOW";
        s.ladderMarks = { 100.0f, 75.0f, 50.0f, 25.0f, 0.0f };
        s.ladderLabels = { "100", "75", "50", "25", "0" };
        s.ladderReading = [&p]
        {
            const auto& fx = p.getAfterglow();
            return valueOf (p, ParamIDs::afterglowOn) > 0.5f
                       ? 100.0f * juce::jmax (valueOf (p, ParamIDs::afterglowAge), fx.getEnsembleNow(), fx.getTapeNow())
                       : 0.0f;
        };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto cents = juce::roundToInt (valueOf (p, ParamIDs::afterglowAge) * synth::Settings::Afterglow::ageCents);
            const auto end = drawNumber (g, juce::String (cents), left.getTopLeft(), h);
            line (g, "CENTS", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            line (g, "EACH NOTE ITS OWN", left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "AGE " + textOf (p, ParamIDs::afterglowAge), "DRIFT " + textOf (p, ParamIDs::afterglowDrift),
                                  "ENSEMBLE " + textOf (p, ParamIDs::afterglowEnsemble), "TAPE " + textOf (p, ParamIDs::afterglowTape) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (8); };
    }

    // LIGHTTRAIL (0.61.0): the division in big digits, the rise and the length; the keys set the trail's way:
    // FLAT (on the note), CLIMB (a fifth up each repeat), FALL (an octave down).
    {
        auto& s = specs[9];
        s.name = "LIGHTTRAIL";
        s.kind = "SYNCED TRAIL  RISE  SPREAD";
        s.onParameterIds = { ParamIDs::trailOn };
        s.powerTooltip = "LIGHTTRAIL on or off: every note leaves a glowing trail. Click POWER (the word) or EDIT for its page";
        struct Way { const char* name; float rise; const char* tip; };
        static constexpr Way ways[] = { { "FLAT", 0.0f, "Each repeat on the note: a plain trail" },
                                        { "CLIMB", 7.0f, "Each repeat a fifth higher: the trail climbs" },
                                        { "FALL", -12.0f, "Each repeat an octave lower: the trail falls away" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& w = ways[k];
            s.keys[(size_t) k] = RackUnit::Key { w.name, w.tip,
                                                 [&p, w] { return std::abs (valueOf (p, ParamIDs::trailRise) - w.rise) < 0.05f; },
                                                 [&p, w] { setValue (p, ParamIDs::trailRise, w.rise); } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::trailLength, "LENGTH" }, RackUnit::Knob { ParamIDs::trailMix, "MIX" } };
        s.ladderTitle = "TRAIL";
        s.ladderMarks = { 0.0f, -6.0f, -12.0f, -24.0f, -48.0f };
        s.ladderLabels = { "0", "-6", "-12", "-24", "-48" };
        s.ladderReading = [&p] { return p.getLightTrail().getTrailDb(); };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto settings = p.getLightTrailSettings();
            const auto end = drawNumber (g, juce::String (settings.riseSemitones, 0), left.getTopLeft(), h);
            line (g, "ST", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            line (g, "EACH REPEAT", left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "EVERY " + textOf (p, ParamIDs::trailDivision), "LENGTH " + textOf (p, ParamIDs::trailLength),
                                  "TONE " + textOf (p, ParamIDs::trailTone), "MIX " + textOf (p, ParamIDs::trailMix) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (9); };
    }

    // BLACKHOLE (0.62.0): HOLD in big digits as seconds, the pull and the size; the keys set how long the haze hangs:
    // FAINT, DEEP, ENDLESS.
    {
        auto& s = specs[10];
        s.name = "BLACKHOLE";
        s.kind = "FROZEN HAZE  HOLD  PULL";
        s.onParameterIds = { ParamIDs::blackholeOn };
        s.powerTooltip = "BLACKHOLE on or off: the last moments of your sound stretched into a haze. Click POWER (the word) or EDIT for its page";
        struct Depth { const char* name; float hold; const char* tip; };
        static constexpr Depth depths[] = { { "FAINT", 0.25f, "A brief shimmer behind the notes" },
                                            { "DEEP", 0.6f, "A haze hanging a few seconds" },
                                            { "ENDLESS", 0.95f, "Clouds that hang for many seconds" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& d = depths[k];
            s.keys[(size_t) k] = RackUnit::Key { d.name, d.tip,
                                                 [&p, d] { return std::abs (valueOf (p, ParamIDs::blackholeHold) - d.hold) < 0.01f; },
                                                 [&p, d] { setValue (p, ParamIDs::blackholeHold, d.hold); } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::blackholeHold, "HOLD" }, RackUnit::Knob { ParamIDs::blackholeMix, "MIX" } };
        s.ladderTitle = "HAZE";
        s.ladderMarks = { 0.0f, -6.0f, -12.0f, -24.0f, -48.0f };
        s.ladderLabels = { "0", "-6", "-12", "-24", "-48" };
        s.ladderReading = [&p] { return p.getBlackHole().getHazeDb(); };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto settings = p.getBlackHoleSettings();
            const auto end = drawNumber (g, juce::String (effects::BlackHole::holdSeconds (settings.hold), 1), left.getTopLeft(), h);
            line (g, "S", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            line (g, "THE HAZE HANGS", left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "PULL " + textOf (p, ParamIDs::blackholePull), "SIZE " + textOf (p, ParamIDs::blackholeSize),
                                  "TONE " + textOf (p, ParamIDs::blackholeTone), "MIX " + textOf (p, ParamIDs::blackholeMix) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (10); };
    }

    // DILATION (0.63.0): the speed in big digits, how far behind and how it comes back; the keys set how slow:
    // DRIFT (a few semitones), SLOWMO (an octave), CRAWL (nearly two).
    {
        auto& s = specs[11];
        s.name = "DILATION";
        s.kind = "TIME SLOWING  SLOW  RAMP";
        s.onParameterIds = { ParamIDs::dilationOn };
        s.powerTooltip = "DILATION on or off: time slowing down, your sound dragged behind real time. Click POWER (the word) or EDIT for its page";
        struct Pace { const char* name; float slow; const char* tip; };
        static constexpr Pace paces[] = { { "DRIFT", 0.15f, "A little slower: a few semitones down" },
                                          { "SLOWMO", 0.5f, "Half speed: an octave down" },
                                          { "CRAWL", 0.9f, "Nearly a quarter speed: almost two octaves down" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& pace = paces[k];
            s.keys[(size_t) k] = RackUnit::Key { pace.name, pace.tip,
                                                 [&p, pace] { return std::abs (valueOf (p, ParamIDs::dilationSlow) - pace.slow) < 0.01f; },
                                                 [&p, pace] { setValue (p, ParamIDs::dilationSlow, pace.slow); } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::dilationSlow, "SLOW" }, RackUnit::Knob { ParamIDs::dilationRamp, "RAMP" } };
        s.ladderTitle = "DRAG";
        s.ladderMarks = { 24.0f, 18.0f, 12.0f, 6.0f, 0.5f };
        s.ladderLabels = { "-24", "-18", "-12", "-6", "0" };
        s.ladderReading = [&p] { return -12.0f * std::log2 (juce::jmax (0.01f, p.getDilation().getSpeed())); };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto settings = p.getDilationSettings();
            const auto speed = settings.on ? p.getDilation().getSpeed() : 1.0f;
            const auto end = drawNumber (g, juce::String (speed, 2), left.getTopLeft(), h);
            line (g, "X", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            line (g, "REAL TIME", left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "BEHIND " + juce::String (settings.on ? p.getDilation().getBehindSeconds() : 0.0f, 1) + " s",
                                  "REACH " + textOf (p, ParamIDs::dilationReach), "RETURN " + textOf (p, ParamIDs::dilationReturn),
                                  "MIX " + textOf (p, ParamIDs::dilationMix) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (11); };
    }

    // REMNANT (0.64.0): how many layers in big digits, how far down each and how long; the keys set how many:
    // SHALLOW (1), DEEPER (2), DEEPEST (3).
    {
        auto& s = specs[12];
        s.name = "REMNANT";
        s.kind = "DREAM LAYERS  MIX  LENGTH";
        s.onParameterIds = { ParamIDs::remnantOn };
        s.powerTooltip = "REMNANT on or off: layers of what you play beneath it, each deeper one slower and lower. Click POWER (the word) or EDIT for its page";
        struct Depth { const char* name; int layers; const char* tip; };
        static constexpr Depth depths[] = { { "SHALLOW", 0, "One layer beneath your sound" },
                                            { "DEEPER", 1, "Two layers, the second a dream of the first" },
                                            { "DEEPEST", 2, "Three layers, each a dream of the one above" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& d = depths[k];
            s.keys[(size_t) k] = RackUnit::Key { d.name, d.tip,
                                                 [&p, d] { return juce::roundToInt (valueOf (p, ParamIDs::remnantLayers)) == d.layers; },
                                                 [&p, d] { setValue (p, ParamIDs::remnantLayers, (float) d.layers); } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::remnantMix, "MIX" }, RackUnit::Knob { ParamIDs::remnantLength, "LENGTH" } };
        s.ladderTitle = "DEPTH";
        s.ladderMarks = { 0.0f, -6.0f, -12.0f, -24.0f, -48.0f };
        s.ladderLabels = { "0", "-6", "-12", "-24", "-48" };
        s.ladderReading = [&p] { return p.getRemnant().getTotalDb(); };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto settings = p.getRemnantSettings();
            const auto end = drawNumber (g, juce::String (juce::jlimit (1, 3, settings.layers + 1)), left.getTopLeft(), h);
            line (g, settings.layers == 0 ? "LAYER" : "LAYERS", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            line (g, "BENEATH YOUR SOUND", left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "STEP " + textOf (p, ParamIDs::remnantStep), "LENGTH " + textOf (p, ParamIDs::remnantLength),
                                  "TAPER " + juce::String (effects::Remnant::taperDb (settings.taper), 1) + " DB", "MIX " + textOf (p, ParamIDs::remnantMix) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (12); };
    }

    // PROXIMITY (0.65.0): CLOSE's boost in big digits, the touches and the room; the keys set how close the
    // microphone is: DISTANT, NEAR, INSIDE (NOISE, ROOM and CLOSE together).
    {
        auto& s = specs[13];
        s.name = "PROXIMITY";
        s.kind = "PLAYING UP CLOSE  NOISE  CLOSE";
        s.onParameterIds = { ParamIDs::proximityOn };
        s.powerTooltip = "PROXIMITY on or off: the sound of playing, heard up close. Click POWER (the word) or EDIT for its page";
        struct Place { const char* name; float noise, room, close; const char* tip; };
        static constexpr Place places[] = { { "DISTANT", 0.25f, 0.2f, 0.1f, "A step back: the touches faint, a little room" },
                                            { "NEAR", 0.5f, 0.35f, 0.4f, "Close: every touch heard, the room around it" },
                                            { "INSIDE", 0.8f, 0.5f, 0.8f, "Inside the instrument: the mechanism loud, the low end close" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& pl = places[k];
            s.keys[(size_t) k] = RackUnit::Key { pl.name, pl.tip,
                                                 [&p, pl] { return std::abs (valueOf (p, ParamIDs::proximityNoise) - pl.noise) < 0.01f
                                                                   && std::abs (valueOf (p, ParamIDs::proximityClose) - pl.close) < 0.01f; },
                                                 [&p, pl]
                                                 {
                                                     setValue (p, ParamIDs::proximityNoise, pl.noise);
                                                     setValue (p, ParamIDs::proximityRoom, pl.room);
                                                     setValue (p, ParamIDs::proximityClose, pl.close);
                                                 } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::proximityNoise, "NOISE" }, RackUnit::Knob { ParamIDs::proximityClose, "CLOSE" } };
        s.ladderTitle = "TOUCH";
        s.ladderMarks = { -12.0f, -24.0f, -36.0f, -48.0f, -60.0f };
        s.ladderLabels = { "-12", "-24", "-36", "-48", "-60" };
        s.ladderReading = [&p] { return p.getProximity().getNoiseDb(); };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto settings = p.getProximitySettings();
            const auto end = drawNumber (g, "+" + juce::String (effects::Proximity::closeDb (settings.close), 1), left.getTopLeft(), h);
            line (g, "DB", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            line (g, "UP CLOSE", left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "NOISE " + textOf (p, ParamIDs::proximityNoise), "ROOM " + textOf (p, ParamIDs::proximityRoom),
                                  "HUM " + textOf (p, ParamIDs::proximityHum), "TONE " + textOf (p, ParamIDs::proximityTone) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (13); };
    }

    // HAZE (0.66.0): the pass in big digits, how far it bends and how often; the keys set how hard it passes:
    // CRUISE, PASSING, RUSH (DEPTH and DOPPLER together).
    {
        auto& s = specs[14];
        s.name = "HAZE";
        s.kind = "PASSING LIGHTS  DEPTH  DOPPLER";
        s.onParameterIds = { ParamIDs::hazeOn };
        s.powerTooltip = "HAZE on or off: your sound sweeping past like streetlights, in time with your song. Click POWER (the word) or EDIT for its page";
        struct Pace { const char* name; float depth, doppler; const char* tip; };
        static constexpr Pace paces[] = { { "CRUISE", 0.3f, 0.2f, "A gentle drift past, barely bending" },
                                          { "PASSING", 0.55f, 0.45f, "Lights sweeping by, the pitch leaning as they pass" },
                                          { "RUSH", 0.85f, 0.8f, "Rushing past, close and fast" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& pc = paces[k];
            s.keys[(size_t) k] = RackUnit::Key { pc.name, pc.tip,
                                                 [&p, pc] { return std::abs (valueOf (p, ParamIDs::hazeDepth) - pc.depth) < 0.01f
                                                                   && std::abs (valueOf (p, ParamIDs::hazeDoppler) - pc.doppler) < 0.01f; },
                                                 [&p, pc]
                                                 {
                                                     setValue (p, ParamIDs::hazeDepth, pc.depth);
                                                     setValue (p, ParamIDs::hazeDoppler, pc.doppler);
                                                 } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::hazeDepth, "DEPTH" }, RackUnit::Knob { ParamIDs::hazeDoppler, "DOPPLER" } };
        s.ladderTitle = "PASS";
        s.ladderMarks = { 12.0f, 9.0f, 6.0f, 3.0f, 1.0f };
        s.ladderLabels = { "-12", "-9", "-6", "-3", "-1" };
        s.ladderReading = [&p] { return -p.getHaze().getLevelDb(); };   // how far it has fallen: further away, more lit
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto settings = p.getHazeSettings();
            const auto shift = settings.on ? p.getHaze().getShiftCents() : 0.0f;
            const auto end = drawNumber (g, (shift >= 0.0f ? "+" : "") + juce::String (juce::roundToInt (shift)), left.getTopLeft(), h);
            line (g, "CENTS", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            line (g, "PASSING", left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "EVERY " + textOf (p, ParamIDs::hazeDivision), "DEPTH " + textOf (p, ParamIDs::hazeDepth),
                                  "DOPPLER " + textOf (p, ParamIDs::hazeDoppler), "WHOOSH " + textOf (p, ParamIDs::hazeWhoosh) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (14); };
    }

    // SPECTRE (0.67.0): the ghost's level in big digits, how far behind and how long it stays; the keys set how
    // strongly it haunts: WHISPER, SHADOW, WRAITH (MIX and AIR together, WRAITH hollow and lingering).
    {
        auto& s = specs[15];
        s.name = "SPECTRE";
        s.kind = "GHOST ON BREATH  MIX  LINGER";
        s.onParameterIds = { ParamIDs::spectreOn };
        s.powerTooltip = "SPECTRE on or off: a whispered ghost of your sound following it. Click POWER (the word) or EDIT for its page";
        struct Haunt { const char* name; float mix, air, linger; const char* tip; };
        static constexpr Haunt haunts[] = { { "WHISPER", 0.3f, 0.85f, 0.3f, "A faint breath behind each note" },
                                            { "SHADOW", 0.55f, 0.55f, 0.45f, "A clear ghost, close behind" },
                                            { "WRAITH", 0.85f, 0.2f, 0.7f, "Hollow and lingering, haunting every phrase" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& h = haunts[k];
            s.keys[(size_t) k] = RackUnit::Key { h.name, h.tip,
                                                 [&p, h] { return std::abs (valueOf (p, ParamIDs::spectreMix) - h.mix) < 0.01f
                                                                  && std::abs (valueOf (p, ParamIDs::spectreAir) - h.air) < 0.01f; },
                                                 [&p, h]
                                                 {
                                                     setValue (p, ParamIDs::spectreMix, h.mix);
                                                     setValue (p, ParamIDs::spectreAir, h.air);
                                                     setValue (p, ParamIDs::spectreLinger, h.linger);
                                                 } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::spectreMix, "MIX" }, RackUnit::Knob { ParamIDs::spectreLinger, "LINGER" } };
        s.ladderTitle = "GHOST";
        s.ladderMarks = { -3.0f, -9.0f, -18.0f, -30.0f, -48.0f };
        s.ladderLabels = { "-3", "-9", "-18", "-30", "-48" };
        s.ladderReading = [&p] { return p.getSpectreSettings().on ? p.getSpectre().getGhostDb() : -100.0f; };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            using Sp = effects::Spectre;
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto settings = p.getSpectreSettings();
            const auto end = drawNumber (g, juce::String (juce::roundToInt (Sp::trailMs (settings.trail))), left.getTopLeft(), h);
            line (g, "MS", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            line (g, "BEHIND", left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "MIX " + textOf (p, ParamIDs::spectreMix), "LINGER " + textOf (p, ParamIDs::spectreLinger),
                                  "AIR " + textOf (p, ParamIDs::spectreAir), "SHIFT " + textOf (p, ParamIDs::spectreShift) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (15); };
    }

    // LEVIATHAN (0.68.0): the note it sings in big letters, how deep and how rough; the keys set how near it comes:
    // DISTANT, CALLING, RISING (MIX and GROWL together).
    {
        auto& s = specs[16];
        s.name = "LEVIATHAN";
        s.kind = "VOICE BENEATH  MIX  GROWL";
        s.onParameterIds = { ParamIDs::leviathanOn };
        s.powerTooltip = "LEVIATHAN on or off: a vast voice singing far beneath what you play. Click POWER (the word) or EDIT for its page";
        struct Call { const char* name; float mix, growl; const char* tip; };
        static constexpr Call calls[] = { { "DISTANT", 0.3f, 0.15f, "A low hum from far off, under the fog" },
                                          { "CALLING", 0.55f, 0.35f, "A clear, slow voice answering beneath you" },
                                          { "RISING", 0.85f, 0.65f, "Huge and near, groaning and creaking" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& c = calls[k];
            s.keys[(size_t) k] = RackUnit::Key { c.name, c.tip,
                                                 [&p, c] { return std::abs (valueOf (p, ParamIDs::leviathanMix) - c.mix) < 0.01f
                                                                  && std::abs (valueOf (p, ParamIDs::leviathanGrowl) - c.growl) < 0.01f; },
                                                 [&p, c]
                                                 {
                                                     setValue (p, ParamIDs::leviathanMix, c.mix);
                                                     setValue (p, ParamIDs::leviathanGrowl, c.growl);
                                                 } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::leviathanMix, "MIX" }, RackUnit::Knob { ParamIDs::leviathanGrowl, "GROWL" } };
        s.ladderTitle = "VOICE";
        s.ladderMarks = { -3.0f, -9.0f, -18.0f, -30.0f, -48.0f };
        s.ladderLabels = { "-3", "-9", "-18", "-30", "-48" };
        s.ladderReading = [&p] { return p.getLeviathanSettings().on ? p.getLeviathan().getLevelDb() : -100.0f; };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto sung = p.getLeviathanSettings().on ? p.getLeviathan().getSungNote() : -1.0f;
            const auto hz = sung < 0.0f ? 0.0 : 440.0 * std::pow (2.0, (sung - 69.0) / 12.0);
            const auto end = drawNumber (g, juce::String (hz, 1), left.getTopLeft(), h);
            line (g, "HZ", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            line (g, sung < 0.0f ? juce::String ("SILENT") : "SINGING " + juce::MidiMessage::getMidiNoteName (juce::roundToInt (sung), true, true, 4),
                  left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "DEPTH " + textOf (p, ParamIDs::leviathanDepth), "MIX " + textOf (p, ParamIDs::leviathanMix),
                                  "GROWL " + textOf (p, ParamIDs::leviathanGrowl), "DELAY " + textOf (p, ParamIDs::leviathanDelay) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (16); };
    }

    // NUCLEARSPRING (0.69.0): the tank's decay in big digits, its drip and size; the keys pick a tank: AMP (a small
    // amp's short, quick one), ORGAN (a long, lush organ tank), SURF (all drip).
    {
        auto& s = specs[17];
        s.name = "NUCLEARSPRING";
        s.kind = "SPRING TANK  MIX  DRIP";
        s.onParameterIds = { ParamIDs::springOn };
        s.powerTooltip = "NUCLEARSPRING on or off: a vintage spring reverb tank, drippy and twangy. Click POWER (the word) or EDIT for its page";
        struct Tank { const char* name; float size, decay, drip; const char* tip; };
        static constexpr Tank tanks[] = { { "AMP", 0.2f, 0.25f, 0.45f, "A small amp's short, quick tank" },
                                          { "ORGAN", 0.85f, 0.65f, 0.55f, "A long, lush organ tank" },
                                          { "SURF", 0.5f, 0.5f, 1.0f, "All drip: the wet, twangy splash" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& t = tanks[k];
            s.keys[(size_t) k] = RackUnit::Key { t.name, t.tip,
                                                 [&p, t] { return std::abs (valueOf (p, ParamIDs::springSize) - t.size) < 0.01f
                                                                  && std::abs (valueOf (p, ParamIDs::springDrip) - t.drip) < 0.01f; },
                                                 [&p, t]
                                                 {
                                                     setValue (p, ParamIDs::springSize, t.size);
                                                     setValue (p, ParamIDs::springDecay, t.decay);
                                                     setValue (p, ParamIDs::springDrip, t.drip);
                                                 } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::springMix, "MIX" }, RackUnit::Knob { ParamIDs::springDrip, "DRIP" } };
        s.ladderTitle = "TANK";
        s.ladderMarks = { -3.0f, -9.0f, -18.0f, -30.0f, -48.0f };
        s.ladderLabels = { "-3", "-9", "-18", "-30", "-48" };
        s.ladderReading = [&p] { return p.getNuclearSpringSettings().on ? p.getNuclearSpring().getLevelDb() : -100.0f; };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            using N = effects::NuclearSpring;
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto settings = p.getNuclearSpringSettings();
            const auto end = drawNumber (g, juce::String (N::decaySeconds (settings.decay), 1), left.getTopLeft(), h);
            line (g, "S", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            line (g, "DECAY", left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "MIX " + textOf (p, ParamIDs::springMix), "DRIP " + textOf (p, ParamIDs::springDrip),
                                  "SIZE " + textOf (p, ParamIDs::springSize), "BOING " + textOf (p, ParamIDs::springBoing) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (17); };
    }

    // BLOOM (0.74.0): how open the bloom is in big digits (%), its settings; the keys set AMOUNT: CLOSE (a touch of
    // the strings and room), HALL (half way), CATHEDRAL (all the way); the ladder the hall's level.
    {
        auto& s = specs[18];
        s.name = "BLOOM";
        s.kind = "STRINGS  HALL  SWELL";
        s.onParameterIds = { ParamIDs::bloomOn };
        s.powerTooltip = "BLOOM on or off: the piano's strings ringing along and a hall opening out. Click POWER (the word) or EDIT for its page";
        struct Stage { const char* name; float amount; const char* tip; };
        static constexpr Stage stages[] = { { "CLOSE", 0.2f, "A touch of the strings and the room: still close" },
                                            { "HALL", 0.55f, "Half way: the strings ringing, the hall opening" },
                                            { "CATHEDRAL", 1.0f, "All the way: vast" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& t = stages[k];
            s.keys[(size_t) k] = RackUnit::Key { t.name, t.tip,
                                                 [&p, t] { return std::abs (valueOf (p, ParamIDs::bloomAmount) - t.amount) < 0.01f; },
                                                 [&p, t] { setValue (p, ParamIDs::bloomAmount, t.amount); } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::bloomAmount, "AMOUNT" }, RackUnit::Knob { ParamIDs::bloomSize, "SIZE" } };
        s.ladderTitle = "HALL";
        s.ladderMarks = { -6.0f, -12.0f, -24.0f, -36.0f, -48.0f };
        s.ladderLabels = { "-6", "-12", "-24", "-36", "-48" };
        s.ladderReading = [&p] { return p.getBloomSettings().on ? p.getBloom().getHallDb() : -100.0f; };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto on = p.getBloomSettings().on;
            const auto end = drawNumber (g, juce::String (juce::roundToInt (100.0f * (on ? p.getBloom().getAmount() : 0.0f))), left.getTopLeft(), h);
            line (g, "%", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            line (g, "IN BLOOM", left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "AMOUNT " + textOf (p, ParamIDs::bloomAmount), "STRINGS " + textOf (p, ParamIDs::bloomResonance),
                                  "SIZE " + textOf (p, ParamIDs::bloomSize), "SWELL " + textOf (p, ParamIDs::bloomSwell) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (18); };
    }

    // LEGION (0.76.0): how many players in big digits, its settings; the keys set SIZE: QUARTET (a few players), SECTION
    // (half), LEGION (all nine); the ladder the players.
    {
        auto& s = specs[19];
        s.name = "LEGION";
        s.kind = "PLAYERS  SPREAD  DRIFT";
        s.onParameterIds = { ParamIDs::legionOn };
        s.powerTooltip = "LEGION on or off: one player to a full section. Click POWER (the word) or EDIT for its page";
        struct Stage { const char* name; float size; const char* tip; };
        static constexpr Stage stages[] = { { "QUARTET", 0.375f, "A few players: four in all" },
                                            { "SECTION", 0.625f, "A section: six in all" },
                                            { "LEGION", 1.0f, "All nine" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& t = stages[k];
            s.keys[(size_t) k] = RackUnit::Key { t.name, t.tip,
                                                 [&p, t] { return std::abs (valueOf (p, ParamIDs::legionSize) - t.size) < 0.01f; },
                                                 [&p, t] { setValue (p, ParamIDs::legionSize, t.size); } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::legionSize, "SIZE" }, RackUnit::Knob { ParamIDs::legionSpread, "SPREAD" } };
        s.ladderTitle = "PLAYERS";
        s.ladderMarks = { 9.0f, 7.0f, 5.0f, 3.0f, 1.0f };
        s.ladderLabels = { "9", "7", "5", "3", "1" };
        s.ladderReading = [&p] { return p.getLegionSettings().on ? effects::Legion::playersAt (p.getLegion().getSize()) : 0.0f; };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto on = p.getLegionSettings().on;
            const auto players = on ? juce::roundToInt (effects::Legion::playersAt (p.getLegion().getSize())) : 1;
            drawNumber (g, juce::String (players), left.getTopLeft(), h);
            line (g, players == 1 ? "PLAYER" : "PLAYERS", left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "SIZE " + textOf (p, ParamIDs::legionSize), "SPREAD " + textOf (p, ParamIDs::legionSpread),
                                  "LOOSE " + textOf (p, ParamIDs::legionLoose), "DETUNE " + textOf (p, ParamIDs::legionDetune) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (19); };
    }

    // OVERCHARGE (0.77.0): how charged in big digits (or the overload), its settings; the keys set CHARGE: GLOW
    // (charged, stable), SURGE (breaking up) and BREAK (all the way); the ladder the energy.
    {
        auto& s = specs[20];
        s.name = "OVERCHARGE";
        s.kind = "CHARGE  GLOW  CHAOS";
        s.onParameterIds = { ParamIDs::overchargeOn };
        s.powerTooltip = "OVERCHARGE on or off: unstable magic, charging then overloading. Click POWER (the word) or EDIT for its page";
        struct Stage { const char* name; float charge; const char* tip; };
        static constexpr Stage stages[] = { { "GLOW", 0.45f, "Charged and still stable: the crystals ring" },
                                            { "SURGE", 0.72f, "Breaking up: the first bursts" },
                                            { "BREAK", 1.0f, "All the way: overloading" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& t = stages[k];
            s.keys[(size_t) k] = RackUnit::Key { t.name, t.tip,
                                                 [&p, t] { return std::abs (valueOf (p, ParamIDs::overchargeCharge) - t.charge) < 0.01f; },
                                                 [&p, t] { setValue (p, ParamIDs::overchargeCharge, t.charge); } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::overchargeCharge, "CHARGE" }, RackUnit::Knob { ParamIDs::overchargeChaos, "CHAOS" } };
        s.ladderTitle = "ENERGY";
        s.ladderMarks = { 1.0f, 0.75f, 0.5f, 0.25f, 0.0f };
        s.ladderLabels = { "MAX", "", "1/2", "", "0" };
        s.ladderReading = [&p] { return p.getOverchargeSettings().on ? 0.5f * (p.getOvercharge().getCharge() + p.getOvercharge().getOverload()) : 0.0f; };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto on = p.getOverchargeSettings().on;
            const auto over = on ? p.getOvercharge().getOverload() : 0.0f;
            const auto charge = on ? p.getOvercharge().getCharge() : 0.0f;
            drawNumber (g, juce::String (juce::roundToInt (100.0f * (over > 0.0f ? over : charge))), left.getTopLeft(), h);
            line (g, over > 0.0f ? "OVERLOAD" : "CHARGED", left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "CHARGE " + textOf (p, ParamIDs::overchargeCharge), "GLOW " + textOf (p, ParamIDs::overchargeGlow),
                                  "CHAOS " + textOf (p, ParamIDs::overchargeChaos), "TONE " + textOf (p, ParamIDs::overchargeTone) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (20); };
    }

    // AFTERMATH (0.79.0): how sealed in, in big digits, and its settings; the keys set SEAL: SHELTER (half under), SEALED
    // (all the way) and back to OPEN SKY; the ladder how sealed.
    {
        auto& s = specs[21];
        s.name = "AFTERMATH";
        s.kind = "SEAL  ROOM  RING";
        s.onParameterIds = { ParamIDs::aftermathOn };
        s.powerTooltip = "AFTERMATH on or off: from under an open sky into a sealed concrete room. Click POWER (the word) or EDIT for its page";
        struct Stage { const char* name; float seal; const char* tip; };
        static constexpr Stage stages[] = { { "OPEN", 0.0f, "Under the open sky: your sound untouched" },
                                            { "SHELTER", 0.5f, "Half under: the room closing in" },
                                            { "SEALED", 1.0f, "Sealed in: concrete, the walls ringing, the machinery humming" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& t = stages[k];
            s.keys[(size_t) k] = RackUnit::Key { t.name, t.tip,
                                                 [&p, t] { return std::abs (valueOf (p, ParamIDs::aftermathSeal) - t.seal) < 0.01f; },
                                                 [&p, t] { setValue (p, ParamIDs::aftermathSeal, t.seal); } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::aftermathSeal, "SEAL" }, RackUnit::Knob { ParamIDs::aftermathRing, "RING" } };
        s.ladderTitle = "SEALED";
        s.ladderMarks = { 1.0f, 0.75f, 0.5f, 0.25f, 0.0f };
        s.ladderLabels = { "ALL", "", "1/2", "", "SKY" };
        s.ladderReading = [&p] { return p.getAftermathSettings().on ? p.getAftermath().getSeal() : 0.0f; };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto seal = p.getAftermathSettings().on ? p.getAftermath().getSeal() : 0.0f;
            drawNumber (g, juce::String (juce::roundToInt (100.0f * seal)), left.getTopLeft(), h);
            line (g, seal < 0.001f ? "OPEN SKY" : seal >= 0.999f ? "SEALED" : "SEALING", left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "SEAL " + textOf (p, ParamIDs::aftermathSeal), "ROOM " + textOf (p, ParamIDs::aftermathRoom),
                                  "RING " + textOf (p, ParamIDs::aftermathRing), "HUM " + textOf (p, ParamIDs::aftermathHum) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (21); };
    }

    // SUBMERGE (0.80.0): how deep, in big digits, and its settings; the keys set DEPTH: SHALLOWS, UNDER and the
    // ABYSS; the ladder how deep.
    {
        auto& s = specs[22];
        s.name = "SUBMERGE";
        s.kind = "DEPTH  MURK  BUBBLES";
        s.onParameterIds = { ParamIDs::submergeOn };
        s.powerTooltip = "SUBMERGE on or off: the sound sinking under water. Click POWER (the word) or EDIT for its page";
        struct Stage { const char* name; float depth; const char* tip; };
        static constexpr Stage stages[] = { { "SHALLOWS", 0.3f, "Just under the surface: the top dulled, the first bubbles" },
                                            { "UNDER", 0.6f, "Under: the pressure bending the pitch, the sea around it" },
                                            { "ABYSS", 1.0f, "The sea floor: dark, bent and drowned" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& t = stages[k];
            s.keys[(size_t) k] = RackUnit::Key { t.name, t.tip,
                                                 [&p, t] { return std::abs (valueOf (p, ParamIDs::submergeDepth) - t.depth) < 0.01f; },
                                                 [&p, t] { setValue (p, ParamIDs::submergeDepth, t.depth); } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::submergeDepth, "DEPTH" }, RackUnit::Knob { ParamIDs::submergeBubbles, "BUBBLES" } };
        s.ladderTitle = "DEPTH";
        s.ladderMarks = { 1.0f, 0.75f, 0.5f, 0.25f, 0.0f };
        s.ladderLabels = { "FLOOR", "", "1/2", "", "DRY" };
        s.ladderReading = [&p] { return p.getSubmergeSettings().on ? p.getSubmerge().getDepth() : 0.0f; };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto depth = p.getSubmergeSettings().on ? p.getSubmerge().getDepth() : 0.0f;
            drawNumber (g, juce::String (juce::roundToInt (100.0f * depth)), left.getTopLeft(), h);
            line (g, depth < 0.001f ? "DRY LAND" : depth >= 0.999f ? "SEA FLOOR" : "SINKING", left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "DEPTH " + textOf (p, ParamIDs::submergeDepth), "MURK " + textOf (p, ParamIDs::submergeMurk),
                                  "BUBBLES " + textOf (p, ParamIDs::submergeBubbles), "SEA " + textOf (p, ParamIDs::submergeSea) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (22); };
    }

    // LOCKSTEP (0.81.0): how drilled, in big digits, and its settings; the keys set AMOUNT: RANKS, MARCH and DRILLED;
    // the ladder how drilled.
    {
        auto& s = specs[23];
        s.name = "LOCKSTEP";
        s.kind = "AMOUNT  GATE  STAMP";
        s.onParameterIds = { ParamIDs::lockstepOn };
        s.powerTooltip = "LOCKSTEP on or off: the sound forced into lockstep. Click POWER (the word) or EDIT for its page";
        struct Stage { const char* name; float amount; const char* tip; };
        static constexpr Stage stages[] = { { "RANKS", 0.35f, "Falling in: the steps marked, the sound still its own" },
                                            { "MARCH", 0.7f, "Marching: cut into steps, squeezed, the boots heard" },
                                            { "DRILLED", 1.0f, "Drilled: every step the same, nothing left between them" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& t = stages[k];
            s.keys[(size_t) k] = RackUnit::Key { t.name, t.tip,
                                                 [&p, t] { return std::abs (valueOf (p, ParamIDs::lockstepAmount) - t.amount) < 0.01f; },
                                                 [&p, t] { setValue (p, ParamIDs::lockstepAmount, t.amount); } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::lockstepAmount, "AMOUNT" }, RackUnit::Knob { ParamIDs::lockstepStamp, "STAMP" } };
        s.ladderTitle = "IN STEP";
        s.ladderMarks = { 1.0f, 0.75f, 0.5f, 0.25f, 0.0f };
        s.ladderLabels = { "ALL", "", "1/2", "", "FREE" };
        s.ladderReading = [&p] { return p.getLockstepSettings().on ? p.getLockstep().getAmount() : 0.0f; };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto amount = p.getLockstepSettings().on ? p.getLockstep().getAmount() : 0.0f;
            drawNumber (g, juce::String (juce::roundToInt (100.0f * amount)), left.getTopLeft(), h);
            line (g, amount < 0.001f ? "FREE" : amount >= 0.999f ? "DRILLED" : "MARCHING", left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "AMOUNT " + textOf (p, ParamIDs::lockstepAmount), "STEP " + textOf (p, ParamIDs::lockstepDivision),
                                  "GATE " + textOf (p, ParamIDs::lockstepGate), "STAMP " + textOf (p, ParamIDs::lockstepStamp) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (23); };
    }
    // COLOSSUS (0.82.0): how big, in big digits, and its settings; the keys set SIZE: GIANT, TITAN and COLOSSUS; the
    // ladder how big.
    {
        auto& s = specs[24];
        s.name = "COLOSSUS";
        s.kind = "SIZE  DEPTH  HALL";
        s.onParameterIds = { ParamIDs::colossusOn };
        s.powerTooltip = "COLOSSUS on or off: the sound made enormous. Click POWER (the word) or EDIT for its page";
        struct Stage { const char* name; float size; const char* tip; };
        static constexpr Stage stages[] = { { "GIANT", 0.35f, "Giant: the octave under it, a big room behind" },
                                            { "TITAN", 0.7f, "Titan: heavier, a vast hall, the ground shaking under each note" },
                                            { "COLOSSUS", 1.0f, "Colossus: as big as it goes" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& t = stages[k];
            s.keys[(size_t) k] = RackUnit::Key { t.name, t.tip,
                                                 [&p, t] { return std::abs (valueOf (p, ParamIDs::colossusSize) - t.size) < 0.01f; },
                                                 [&p, t] { setValue (p, ParamIDs::colossusSize, t.size); } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::colossusSize, "SIZE" }, RackUnit::Knob { ParamIDs::colossusHall, "HALL" } };
        s.ladderTitle = "SCALE";
        s.ladderMarks = { 1.0f, 0.75f, 0.5f, 0.25f, 0.0f };
        s.ladderLabels = { "MAX", "", "1/2", "", "AS IS" };
        s.ladderReading = [&p] { return p.getColossusSettings().on ? p.getColossus().getSize() : 0.0f; };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto size = p.getColossusSettings().on ? p.getColossus().getSize() : 0.0f;
            drawNumber (g, juce::String (juce::roundToInt (100.0f * size)), left.getTopLeft(), h);
            line (g, size < 0.001f ? "AS IT IS" : size < 0.5f ? "GIANT" : size < 0.999f ? "TITAN" : "COLOSSUS",
                  left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "SIZE " + textOf (p, ParamIDs::colossusSize), "DEPTH " + textOf (p, ParamIDs::colossusDepth),
                                  "HALL " + textOf (p, ParamIDs::colossusHall), "BOOM " + textOf (p, ParamIDs::colossusBoom) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (24); };
    }
    // CANYON (0.84.0): how far in, in big digits, and its settings; the keys set AMOUNT: MESA, CANYON and GORGE; the
    // ladder the echoes coming back.
    {
        auto& s = specs[25];
        s.name = "CANYON";
        s.kind = "NEAR  FAR  REPEATS";
        s.onParameterIds = { ParamIDs::canyonOn };
        s.powerTooltip = "CANYON on or off: the sound's echoes off rock walls. Click POWER (the word) or EDIT for its page";
        struct Stage { const char* name; float amount; const char* tip; };
        static constexpr Stage stages[] = { { "MESA", 0.3f, "Mesa: a slap off the rocks close by" },
                                            { "CANYON", 0.6f, "Canyon: the walls answer and the far wall replies in time" },
                                            { "GORGE", 1.0f, "Gorge: deep in, every wall answering" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& t = stages[k];
            s.keys[(size_t) k] = RackUnit::Key { t.name, t.tip,
                                                 [&p, t] { return std::abs (valueOf (p, ParamIDs::canyonAmount) - t.amount) < 0.01f; },
                                                 [&p, t] { setValue (p, ParamIDs::canyonAmount, t.amount); } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::canyonAmount, "AMOUNT" }, RackUnit::Knob { ParamIDs::canyonRepeats, "REPEATS" } };
        s.ladderTitle = "ECHO";
        s.ladderMarks = { 1.0f, 0.75f, 0.5f, 0.25f, 0.0f };
        s.ladderLabels = { "MAX", "", "1/2", "", "NONE" };
        s.ladderReading = [&p]
        {
            if (! p.getCanyonSettings().on)
                return 0.0f;
            const auto& c = p.getCanyon();
            auto level = 0.0f;
            for (int k = 0; k <= effects::Canyon::numNear; ++k)
                level = juce::jmax (level, c.getWallLevel (k));
            return level;
        };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto amount = p.getCanyonSettings().on ? p.getCanyon().getAmount() : 0.0f;
            drawNumber (g, juce::String (juce::roundToInt (100.0f * amount)), left.getTopLeft(), h);
            line (g, amount < 0.001f ? "OPEN" : amount < 0.45f ? "MESA" : amount < 0.8f ? "CANYON" : "GORGE",
                  left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "AMOUNT " + textOf (p, ParamIDs::canyonAmount), "NEAR " + textOf (p, ParamIDs::canyonSize),
                                  "FAR " + textOf (p, ParamIDs::canyonFar), "BACK " + textOf (p, ParamIDs::canyonRepeats) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (25); };
    }
    // JACK-IN (0.85.0): how much is taken, in big digits, and its settings; the keys set AMOUNT: PROBE, BREACH and
    // TAKEOVER; the ladder the share of the last bar's slices taken.
    {
        auto& s = specs[26];
        s.name = "JACK-IN";
        s.kind = "SLICE  REACH  CHAOS";
        s.onParameterIds = { ParamIDs::jackinOn };
        s.powerTooltip = "JACK-IN on or off: something breaks into the sound and takes the phrase over. Click POWER (the word) or EDIT for its page";
        struct Stage { const char* name; float amount; const char* tip; };
        static constexpr Stage stages[] = { { "PROBE", 0.3f, "Probe: now and then a slice is taken" },
                                            { "BREACH", 0.65f, "Breach: most of the phrase is cut up and replayed" },
                                            { "TAKEOVER", 1.0f, "Takeover: nearly every slice is someone else's" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& t = stages[k];
            s.keys[(size_t) k] = RackUnit::Key { t.name, t.tip,
                                                 [&p, t] { return std::abs (valueOf (p, ParamIDs::jackinAmount) - t.amount) < 0.01f; },
                                                 [&p, t] { setValue (p, ParamIDs::jackinAmount, t.amount); } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::jackinAmount, "AMOUNT" }, RackUnit::Knob { ParamIDs::jackinChaos, "CHAOS" } };
        s.ladderTitle = "TAKEN";
        s.ladderMarks = { 1.0f, 0.75f, 0.5f, 0.25f, 0.0f };
        s.ladderLabels = { "ALL", "", "1/2", "", "NONE" };
        s.ladderReading = [&p]
        {
            if (! p.getJackInSettings().on)
                return 0.0f;
            const auto& j = p.getJackIn();
            const auto count = j.getSliceCount();
            const auto span = juce::jmin (count, juce::jmin (effects::JackIn::maxHistoryKept, j.getSlicesPerBar()));
            if (span <= 0)
                return 0.0f;
            int taken = 0;
            for (int k = count - span; k < count; ++k)
                taken += j.getMove (k) != effects::JackIn::Move::dry ? 1 : 0;
            return (float) taken / (float) span;
        };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto amount = p.getJackInSettings().on ? p.getJackIn().getAmount() : 0.0f;
            drawNumber (g, juce::String (juce::roundToInt (100.0f * amount)), left.getTopLeft(), h);
            line (g, amount < 0.001f ? "CLEAN" : amount < 0.45f ? "PROBE" : amount < 0.8f ? "BREACH" : "TAKEOVER",
                  left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "AMOUNT " + textOf (p, ParamIDs::jackinAmount), "SLICE " + textOf (p, ParamIDs::jackinSlice),
                                  "REACH " + textOf (p, ParamIDs::jackinReach), "CHAOS " + textOf (p, ParamIDs::jackinChaos) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (26); };
    }

    // SWEEP (0.87.0): where the sweep is in big digits (%), the cutoff, its settings; the keys set AMOUNT: DRIFT (a
    // gentle sweep), SWEEP (most of the way), SCREAM (all of it); the ladder where the sweep is now.
    {
        auto& s = specs[27];
        s.name = "SWEEP";
        s.kind = "FILTER  RESONANCE  PHASER";
        s.onParameterIds = { ParamIDs::sweepOn };
        s.powerTooltip = "SWEEP on or off: a resonant analogue sweep locked to the song. Click POWER (the word) or EDIT for its page";
        struct Stage { const char* name; float amount; const char* tip; };
        static constexpr Stage stages[] = { { "DRIFT", 0.3f, "A gentle sweep: the filter breathing with the song" },
                                            { "SWEEP", 0.65f, "Most of the way: the sweep wide and singing at the top" },
                                            { "SCREAM", 1.0f, "All of it: the widest sweep, the resonance near-screaming at the peak" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& t = stages[k];
            s.keys[(size_t) k] = RackUnit::Key { t.name, t.tip,
                                                 [&p, t] { return std::abs (valueOf (p, ParamIDs::sweepAmount) - t.amount) < 0.01f; },
                                                 [&p, t] { setValue (p, ParamIDs::sweepAmount, t.amount); } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::sweepAmount, "AMOUNT" }, RackUnit::Knob { ParamIDs::sweepResonance, "RESONANCE" } };
        s.ladderTitle = "SWEEP";
        s.ladderMarks = { 1.0f, 0.75f, 0.5f, 0.25f, 0.0f };
        s.ladderLabels = { "TOP", "", "1/2", "", "LOW" };
        s.ladderReading = [&p]
        {
            const auto& fx = p.getSweep();
            return p.getSweepSettings().on && ! fx.isResting() ? fx.getPosition() : 0.0f;
        };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto& fx = p.getSweep();
            const auto live = p.getSweepSettings().on && ! fx.isResting();
            const auto hz = live ? fx.getCutoffHz() : 20000.0f;
            const auto end = drawNumber (g, hz >= 1000.0f ? juce::String (hz / 1000.0f, 1) : juce::String (juce::roundToInt (hz)), left.getTopLeft(), h);
            line (g, hz >= 1000.0f ? "kHz" : "Hz", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            line (g, live ? "CUTOFF" : "OPEN", left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "AMOUNT " + textOf (p, ParamIDs::sweepAmount), "LENGTH " + textOf (p, ParamIDs::sweepLength),
                                  "SHAPE " + textOf (p, ParamIDs::sweepShape), "RES " + textOf (p, ParamIDs::sweepResonance) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (27); };
    }

    // REDLINE (0.88.0): the revs in big digits (RPM x 1000), the gear and its settings; the keys set THROTTLE: IDLE,
    // REV, REDLINE; the ladder the revs now.
    {
        auto& s = specs[28];
        s.name = "REDLINE";
        s.kind = "THROB  SCREAM  WHINE";
        s.onParameterIds = { ParamIDs::redlineOn };
        s.powerTooltip = "REDLINE on or off: the sound as a revving engine in time with the song. Click POWER (the word) or EDIT for its page";
        struct Stage { const char* name; float amount; const char* tip; };
        static constexpr Stage stages[] = { { "IDLE", 0.3f, "Idling: the throb under every note, the engine just turning over" },
                                            { "REV", 0.65f, "Revving: the scream climbing through every gear" },
                                            { "REDLINE", 1.0f, "Flat out: the throb, the scream and the whine all the way" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& t = stages[k];
            s.keys[(size_t) k] = RackUnit::Key { t.name, t.tip,
                                                 [&p, t] { return std::abs (valueOf (p, ParamIDs::redlineThrottle) - t.amount) < 0.01f; },
                                                 [&p, t] { setValue (p, ParamIDs::redlineThrottle, t.amount); } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::redlineThrottle, "THROTTLE" }, RackUnit::Knob { ParamIDs::redlineScream, "SCREAM" } };
        s.ladderTitle = "RPM";
        s.ladderMarks = { 1.0f, 0.75f, 0.5f, 0.25f, 0.0f };
        s.ladderLabels = { "RED", "", "1/2", "", "IDLE" };
        s.ladderReading = [&p]
        {
            const auto& fx = p.getRedline();
            return p.getRedlineSettings().on && ! fx.isResting() ? fx.getRevs() * fx.getThrottle() : 0.0f;
        };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto& fx = p.getRedline();
            const auto live = p.getRedlineSettings().on && ! fx.isResting();
            const auto rpm = live ? 0.8f + 7.2f * fx.getRevs() * fx.getThrottle() : 0.0f;
            const auto end = drawNumber (g, juce::String (rpm, 1), left.getTopLeft(), h);
            line (g, "x1000", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            line (g, live ? "RPM  GEAR " + juce::String (fx.getGear()) : "ENGINE OFF", left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "THROTTLE " + textOf (p, ParamIDs::redlineThrottle), "GEAR " + textOf (p, ParamIDs::redlineGear),
                                  "THROB " + textOf (p, ParamIDs::redlineThrob), "SCREAM " + textOf (p, ParamIDs::redlineScream) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (28); };
    }

    // FREEZE TAG (0.89.0): the beat in the cycle in big digits, GO or FREEZE, its settings; the keys set AMOUNT: PEEK, FREEZE,
    // STATUE; the ladder how frozen it is now.
    {
        auto& s = specs[29];
        s.name = "FREEZE TAG";
        s.kind = "FREEZE  TREMBLE  CAUGHT";
        s.onParameterIds = { ParamIDs::freezeOn };
        s.powerTooltip = "FREEZE TAG on or off: in time with the song the sound plays, then freezes. Click POWER (the word) or EDIT for its page";
        struct Stage { const char* name; float amount; const char* tip; };
        static constexpr Stage stages[] = { { "PEEK", 0.4f, "A light freeze: the sound dips and a ghost of it hangs under" },
                                            { "FREEZE", 0.75f, "Most of the way: the sound all but stops and its ghost holds the moment" },
                                            { "STATUE", 1.0f, "All of it: dead still, only the trembling ghost left" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& t = stages[k];
            s.keys[(size_t) k] = RackUnit::Key { t.name, t.tip,
                                                 [&p, t] { return std::abs (valueOf (p, ParamIDs::freezeAmount) - t.amount) < 0.01f; },
                                                 [&p, t] { setValue (p, ParamIDs::freezeAmount, t.amount); } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::freezeAmount, "AMOUNT" }, RackUnit::Knob { ParamIDs::freezeTremble, "TREMBLE" } };
        s.ladderTitle = "FROZEN";
        s.ladderMarks = { 1.0f, 0.75f, 0.5f, 0.25f, 0.0f };
        s.ladderLabels = { "STILL", "", "1/2", "", "GO" };
        s.ladderReading = [&p]
        {
            const auto& fx = p.getFreezeTag();
            return p.getFreezeTagSettings().on && ! fx.isResting() ? fx.getGate() * fx.getAmount() : 0.0f;
        };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto& fx = p.getFreezeTag();
            const auto settings = p.getFreezeTagSettings();
            const auto live = settings.on && ! fx.isResting();
            const auto beats = effects::FreezeTag::cycleBeats[(size_t) settings.cycle];
            const auto beat = live ? 1 + (int) (fx.getPosition() * beats) : 0;
            const auto end = drawNumber (g, juce::String (beat), left.getTopLeft(), h);
            line (g, "/" + juce::String ((int) beats), { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            line (g, ! live ? "STILL OFF" : fx.getGate() > 0.5f ? (fx.wasCaught() ? "CAUGHT!" : "FREEZE") : "GO",
                  left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "AMOUNT " + textOf (p, ParamIDs::freezeAmount), "CYCLE " + textOf (p, ParamIDs::freezeCycle),
                                  "HOLD " + textOf (p, ParamIDs::freezeHold), "TREMBLE " + textOf (p, ParamIDs::freezeTremble) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (29); };
    }

    // CROSSROADS (0.90.0): LIGHT or DARK in big letters, the pull in steps, its settings; the keys set AMOUNT: DOUBT,
    // TORN, CHOSEN; the ladder how dark it is now.
    {
        auto& s = specs[30];
        s.name = "CROSSROADS";
        s.kind = "LIGHT  DARK  IN KEY";
        s.onParameterIds = { ParamIDs::crossOn };
        s.powerTooltip = "CROSSROADS on or off: the sound pulled between light and dark in time with the song. Click POWER (the word) or EDIT for its page";
        struct Stage { const char* name; float amount; const char* tip; };
        static constexpr Stage stages[] = { { "DOUBT", 0.35f, "A light pull: the sides only colour the sound, light then dark" },
                                            { "TORN", 0.7f, "Hard: the dark side pulls every note down the scale, in key" },
                                            { "CHOSEN", 1.0f, "All the way: the dark side pulls the notes as far as PULL goes" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& t = stages[k];
            s.keys[(size_t) k] = RackUnit::Key { t.name, t.tip,
                                                 [&p, t] { return std::abs (valueOf (p, ParamIDs::crossAmount) - t.amount) < 0.01f; },
                                                 [&p, t] { setValue (p, ParamIDs::crossAmount, t.amount); } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::crossAmount, "AMOUNT" }, RackUnit::Knob { ParamIDs::crossDark, "DARK" } };
        s.ladderTitle = "SIDE";
        s.ladderMarks = { 1.0f, 0.75f, 0.5f, 0.25f, 0.0f };
        s.ladderLabels = { "DARK", "", "", "", "LIGHT" };
        s.ladderReading = [&p]
        {
            const auto& fx = p.getCrossroads();
            return p.getCrossroadsSettings().on && ! fx.isResting() ? fx.getDarkness() : 0.0f;
        };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto& fx = p.getCrossroads();
            const auto pull = p.getCrossroadsPull();
            const auto live = pull.on && ! fx.isResting();
            const auto steps = pull.on ? synth::crossroads::stepsFor (pull.amount, pull.pull) : 0;
            const auto end = drawNumber (g, juce::String (steps), left.getTopLeft(), h);
            line (g, steps == 1 ? "STEP" : "STEPS", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            line (g, ! live ? "STILL OFF" : fx.getDarkness() > 0.5f ? "DARK" : "LIGHT",
                  left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "AMOUNT " + textOf (p, ParamIDs::crossAmount), "LENGTH " + textOf (p, ParamIDs::crossLength),
                                  "KEY " + textOf (p, ParamIDs::crossKey) + " " + textOf (p, ParamIDs::crossScale).toUpperCase(),
                                  "PULL " + textOf (p, ParamIDs::crossPull) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (30); };
    }
    // GEARWORKS (0.91.0): the step in the turn in big digits, the gears' ratio, its settings; the keys set AMOUNT:
    // IDLE, GRINDING, FULL STEAM; the ladder how hard the machinery bites now.
    {
        auto& s = specs[31];
        s.name = "GEARWORKS";
        s.kind = "GEARS  METAL  STEAM";
        s.onParameterIds = { ParamIDs::gearOn };
        s.powerTooltip = "GEARWORKS on or off: the sound caught in the machinery, in time with the song. Click POWER (the word) or EDIT for its page";
        struct Stage { const char* name; float amount; const char* tip; };
        static constexpr Stage stages[] = { { "IDLE", 0.35f, "Ticking over: the gears nick the sound and the metal hums" },
                                            { "GRINDING", 0.7f, "Hard at work: deep cuts, struck metal and steam" },
                                            { "FULL STEAM", 1.0f, "The whole machine: every tooth bites and clanks" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& t = stages[k];
            s.keys[(size_t) k] = RackUnit::Key { t.name, t.tip,
                                                 [&p, t] { return std::abs (valueOf (p, ParamIDs::gearAmount) - t.amount) < 0.01f; },
                                                 [&p, t] { setValue (p, ParamIDs::gearAmount, t.amount); } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::gearAmount, "AMOUNT" }, RackUnit::Knob { ParamIDs::gearMetal, "METAL" } };
        s.ladderTitle = "BITE";
        s.ladderMarks = { 1.0f, 0.75f, 0.5f, 0.25f, 0.0f };
        s.ladderLabels = { "FULL", "", "", "", "IDLE" };
        s.ladderReading = [&p]
        {
            const auto& fx = p.getGearworks();
            return p.getGearworksSettings().on && ! fx.isResting() ? fx.getAmount() * (fx.getTeeth() != 0 ? 1.0f : 0.4f) : 0.0f;
        };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto& fx = p.getGearworks();
            const auto settings = p.getGearworksSettings();
            const auto live = settings.on && ! fx.isResting();
            const auto turn = effects::Gearworks::turnSteps (settings.ratio);
            const auto end = drawNumber (g, juce::String (live ? fx.getStep() + 1 : 0), left.getTopLeft(), h);
            line (g, "/" + juce::String (turn), { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            line (g, ! live ? "STILL OFF" : fx.getTeeth() != 0 ? "CLANK" : "TURNING",
                  left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "AMOUNT " + textOf (p, ParamIDs::gearAmount), "GEARS " + textOf (p, ParamIDs::gearRatio),
                                  "STEP " + textOf (p, ParamIDs::gearDivision), "METAL " + textOf (p, ParamIDs::gearMetal) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (31); };
    }
    // RAGTIME (0.92.0): the roll's step in big digits, what's playing of it, its settings; the keys set AMOUNT:
    // BEATS, SYNCOPATED, FULL ROLL (one for each tier); the ladder how much of the roll plays.
    {
        auto& s = specs[32];
        s.name = "RAGTIME";
        s.kind = "PIANO ROLL  STRIDE";
        s.onParameterIds = { ParamIDs::ragtimeOn };
        s.powerTooltip = "RAGTIME on or off: every held note struck again on a player piano's roll, in time with the song. Click POWER (the word) or EDIT for its page";
        struct Stage { const char* name; float amount; const char* tip; };
        static constexpr Stage stages[] = { { "BEATS", 0.3f, "The roll's main beats: an oom-pah under what you hold" },
                                            { "SYNCOPATED", 0.6f, "The syncopations punched in too" },
                                            { "FULL ROLL", 1.0f, "The whole roll, pickups and all" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& t = stages[k];
            s.keys[(size_t) k] = RackUnit::Key { t.name, t.tip,
                                                 [&p, t] { return std::abs (valueOf (p, ParamIDs::ragtimeAmount) - t.amount) < 0.01f; },
                                                 [&p, t] { setValue (p, ParamIDs::ragtimeAmount, t.amount); } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::ragtimeAmount, "AMOUNT" }, RackUnit::Knob { ParamIDs::ragtimeSwing, "SWING" } };
        s.ladderTitle = "ROLL";
        s.ladderMarks = { 1.0f, 0.75f, 0.5f, 0.25f, 0.0f };
        s.ladderLabels = { "FULL", "", "", "", "OFF" };
        s.ladderReading = [&p]
        {
            const auto r = p.getRagtimeSettings();
            return r.on ? (float) synth::ragtime::tiersAt (r.amount) / 3.0f : 0.0f;
        };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto r = p.getRagtimeSettings();
            const auto step = r.playing() ? p.getRagtimeStep() : -1;
            const auto end = drawNumber (g, juce::String (step >= 0 ? step + 1 : 0), left.getTopLeft(), h);
            line (g, "/16", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            line (g, ! r.playing() ? "ROLL STILL" : r.stride ? "STRIDE" : "ALL HANDS",
                  left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "AMOUNT " + textOf (p, ParamIDs::ragtimeAmount), "ROLL " + textOf (p, ParamIDs::ragtimePattern),
                                  "STEP " + textOf (p, ParamIDs::ragtimeDivision), "SWING " + textOf (p, ParamIDs::ragtimeSwing) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (32); };
    }
    // SORT (0.93.0): the place playing of the window in big digits, the order, its settings; the keys set AMOUNT:
    // TIDY, FILED, SORTED; the ladder how much is re-filed.
    {
        auto& s = specs[33];
        s.name = "SORT";
        s.kind = "PHRASE  RE-FILED";
        s.onParameterIds = { ParamIDs::sortOn };
        s.powerTooltip = "SORT on or off: the phrase cut into pieces in time with the song and played back a window later, re-filed in order. Click POWER (the word) or EDIT for its page";
        struct Stage { const char* name; float amount; const char* tip; };
        static constexpr Stage stages[] = { { "TIDY", 0.35f, "The re-filed phrase under the live one" },
                                            { "FILED", 0.7f, "Mostly the re-filed phrase, the live one behind it" },
                                            { "SORTED", 1.0f, "Only the re-filed phrase" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& t = stages[k];
            s.keys[(size_t) k] = RackUnit::Key { t.name, t.tip,
                                                 [&p, t] { return std::abs (valueOf (p, ParamIDs::sortAmount) - t.amount) < 0.01f; },
                                                 [&p, t] { setValue (p, ParamIDs::sortAmount, t.amount); } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::sortAmount, "AMOUNT" }, RackUnit::Knob { ParamIDs::sortStrike, "STRIKE" } };
        s.ladderTitle = "FILED";
        s.ladderMarks = { 1.0f, 0.75f, 0.5f, 0.25f, 0.0f };
        s.ladderLabels = { "ALL", "", "", "", "LIVE" };
        s.ladderReading = [&p] { return p.getSortSettings().on ? p.getSort().getAmount() : 0.0f; };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto& fx = p.getSort();
            const auto on = p.getSortSettings().on && ! fx.isResting();
            const auto place = on ? fx.getPlace() : -1;
            const auto end = drawNumber (g, juce::String (place >= 0 ? place + 1 : 0), left.getTopLeft(), h);
            line (g, "/" + juce::String (juce::jmax (1, fx.getSliceCount())), { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            line (g, place >= 0 ? "FILING " + textOf (p, ParamIDs::sortOrder) : on ? "LISTENING" : "LIVE",
                  left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "AMOUNT " + textOf (p, ParamIDs::sortAmount), "ORDER " + textOf (p, ParamIDs::sortOrder),
                                  "SLICE " + textOf (p, ParamIDs::sortSlice), "WINDOW " + textOf (p, ParamIDs::sortLength) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (33); };
    }

    // WOBBLE (0.97.0): the wobble's speed now in big type, the cutoff, its settings; the keys set AMOUNT: WUB, GROWL,
    // FILTHY; the ladder how open the wobble is now.
    {
        auto& s = specs[34];
        s.name = "WOBBLE";
        s.kind = "FILTER  TALK  DRIVE";
        s.onParameterIds = { ParamIDs::wobbleOn };
        s.powerTooltip = "WOBBLE on or off: the dubstep wobble, locked to the song and changing speed beat by beat. Click POWER (the word) or EDIT for its page";
        struct Stage { const char* name; float amount; const char* tip; };
        static constexpr Stage stages[] = { { "WUB", 0.35f, "A gentle wobble: the filter pulsing with the song" },
                                            { "GROWL", 0.7f, "Most of the way: the wobble deep, talking where TALK is up" },
                                            { "FILTHY", 1.0f, "All of it: shut to wide open on every wobble, driven hard" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& t = stages[k];
            s.keys[(size_t) k] = RackUnit::Key { t.name, t.tip,
                                                 [&p, t] { return std::abs (valueOf (p, ParamIDs::wobbleAmount) - t.amount) < 0.01f; },
                                                 [&p, t] { setValue (p, ParamIDs::wobbleAmount, t.amount); } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::wobbleAmount, "AMOUNT" }, RackUnit::Knob { ParamIDs::wobbleTalk, "TALK" } };
        s.ladderTitle = "OPEN";
        s.ladderMarks = { 1.0f, 0.75f, 0.5f, 0.25f, 0.0f };
        s.ladderLabels = { "OPEN", "", "1/2", "", "SHUT" };
        s.ladderReading = [&p]
        {
            const auto& fx = p.getWobble();
            return p.getWobbleSettings().on && ! fx.isResting() ? fx.getOpen() * fx.getAmount() : 0.0f;
        };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            using W = effects::Wobble;
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto settings = p.getWobbleSettings();
            const auto& fx = p.getWobble();
            const auto live = settings.on && ! fx.isResting();
            const auto rate = W::rateAt (live ? fx.getBeat() : 0.0, settings.pattern);
            // The speed as a number of wobbles a beat (the digits can't draw "1/8 T").
            const auto end = drawNumber (g, juce::String (rate < 1.0f ? 0.5f : rate, rate < 1.0f ? 1 : 0), left.getTopLeft(), h);
            line (g, "/BEAT", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            line (g, live ? W::rateName (rate) + "  " + juce::String (juce::roundToInt (fx.getCutoffHz())) + " Hz" : "OPEN",
                  left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "AMOUNT " + textOf (p, ParamIDs::wobbleAmount), "PATTERN " + textOf (p, ParamIDs::wobblePattern),
                                  "TALK " + textOf (p, ParamIDs::wobbleTalk), "DRIVE " + textOf (p, ParamIDs::wobbleDrive) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (34); };
    }
    // RUNNER (1.0.0): the strikes a beat in big digits, the speed, its settings; the keys set AMOUNT: JOG, RUN,
    // SPRINT; the ladder the speed (a step a fifth).
    {
        auto& s = specs[35];
        s.name = "RUNNER";
        s.kind = "THE CHASE  STRIKES";
        s.onParameterIds = { ParamIDs::runnerOn };
        s.powerTooltip = "RUNNER on or off: every held note struck again in time with the song, faster with every fifth of AMOUNT. Click POWER (the word) or EDIT for its page";
        struct Stage { const char* name; float amount; const char* tip; };
        static constexpr Stage stages[] = { { "JOG", 0.1f, "Quarter notes: every held note struck on the beat" },
                                            { "RUN", 0.5f, "Sixteenths: the chase on" },
                                            { "SPRINT", 0.9f, "64ths: the strikes become a roll" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& t = stages[k];
            s.keys[(size_t) k] = RackUnit::Key { t.name, t.tip,
                                                 [&p, t] { return synth::runner::speedAt (valueOf (p, ParamIDs::runnerAmount)) == synth::runner::speedAt (t.amount); },
                                                 [&p, t] { setValue (p, ParamIDs::runnerAmount, t.amount); } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::runnerAmount, "AMOUNT" }, RackUnit::Knob { ParamIDs::runnerLift, "LIFT" } };
        s.ladderTitle = "SPEED";
        s.ladderMarks = { 1.0f, 0.8f, 0.6f, 0.4f, 0.2f };
        s.ladderLabels = { "1/64", "1/32", "1/16", "1/8", "1/4" };
        s.ladderReading = [&p]
        {
            const auto r = p.getRunnerSettings();
            return r.on ? (float) r.speed() / 5.0f : 0.0f;
        };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto r = p.getRunnerSettings();
            const auto speed = r.on ? r.speed() : 0;
            const auto perBeat = speed > 0 ? juce::roundToInt (1.0 / synth::runner::beatsPerStrike (speed)) : 0;
            const auto end = drawNumber (g, juce::String (perBeat), left.getTopLeft(), h);
            line (g, "/BEAT", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            line (g, speed > 0 ? "STRIKING " + synth::runner::speedNames[speed] : "STANDING",
                  left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "AMOUNT " + textOf (p, ParamIDs::runnerAmount), "SPEED " + synth::runner::speedNames[speed],
                                  "ACCENT " + textOf (p, ParamIDs::runnerAccent), "LIFT " + textOf (p, ParamIDs::runnerLift) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (35); };
    }
    // PRESS (1.3.0): the presses so far in big digits, the last note pressed and its style, the settings; the keys set
    // AMOUNT: TOUCH, PRESS, EVERY NOTE; the ladder how far the newest note is pressed now.
    {
        auto& s = specs[36];
        s.name = "PRESS";
        s.kind = "THE LEFT HAND  BENDS";
        s.onParameterIds = { ParamIDs::pressOn };
        s.powerTooltip = "PRESS on or off: notes pressed up the scale after they're struck, as a koto player presses the string, in time with the song. Click POWER (the word) or EDIT for its page";
        struct Stage { const char* name; float amount; const char* tip; };
        static constexpr Stage stages[] = { { "TOUCH", 0.25f, "A quarter of the notes pressed" },
                                            { "PRESS", 0.6f, "Most notes pressed" },
                                            { "EVERY NOTE", 1.0f, "Every note pressed" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& t = stages[k];
            s.keys[(size_t) k] = RackUnit::Key { t.name, t.tip,
                                                 [&p, t] { return std::abs (valueOf (p, ParamIDs::pressAmount) - t.amount) < 0.01f; },
                                                 [&p, t] { setValue (p, ParamIDs::pressAmount, t.amount); } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::pressAmount, "AMOUNT" }, RackUnit::Knob { ParamIDs::pressSpeed, "SPEED" } };
        s.ladderTitle = "BEND";
        s.ladderMarks = { 1.0f, 0.75f, 0.5f, 0.25f, 0.0f };
        s.ladderLabels = { "+4", "+3", "+2", "+1", "0" };
        s.ladderReading = [&p]
        {
            const auto r = p.getPressSettings();
            return r.pressing() ? juce::jlimit (0.0f, 1.0f, (float) p.getPressNow() / 400.0f) : 0.0f;
        };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto r = p.getPressSettings();
            const auto last = p.getPressLast();
            const auto end = drawNumber (g, juce::String (r.pressing() ? juce::jmax (0, p.getPressCount()) : 0), left.getTopLeft(), h);
            line (g, "PRESSED", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            const auto lastText = last >= 0 && r.pressing()
                                ? synth::sirocco::keyNames[(last % 1000) % 12] + juce::String ((last % 1000) / 12 - 1) + " " + synth::press::styleNames[juce::jlimit (0, 3, last / 1000)]
                                : juce::String (r.on ? "WAITING" : "RESTING");
            line (g, lastText, left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "AMOUNT " + textOf (p, ParamIDs::pressAmount), "STYLE " + textOf (p, ParamIDs::pressStyle),
                                  "WHEN " + textOf (p, ParamIDs::pressDivision), synth::sirocco::keyNames[r.key] + " " + synth::arp::scaleNames[r.scale].toUpperCase() },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (36); };
    }
    // POLYMETER (1.4.0): the meters in, in big digits ("4:3:5"), the strikes so far, the cycle; the keys set AMOUNT:
    // PULSE (4 alone), CROSS (4 against 3) and ANTI-GROOVE (all four); the ladder the meters in.
    {
        auto& s = specs[37];
        s.name = "POLYMETER";
        s.kind = "THE METERS  CROSS";
        s.onParameterIds = { ParamIDs::polyOn };
        s.powerTooltip = "POLYMETER on or off: the held notes struck again in several meters at once (4, 3, 5, 7 a cycle), in time with the song. Click POWER (the word) or EDIT for its page";
        struct Stage { const char* name; float amount; const char* tip; };
        static constexpr Stage stages[] = { { "PULSE", 0.15f, "4 strikes a cycle: the pulse alone" },
                                            { "CROSS", 0.4f, "4 against 3" },
                                            { "ANTI-GROOVE", 0.9f, "4, 3, 5 and 7 at once" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& t = stages[k];
            s.keys[(size_t) k] = RackUnit::Key { t.name, t.tip,
                                                 [&p, t] { return synth::polymeter::metersAt (valueOf (p, ParamIDs::polyAmount)) == synth::polymeter::metersAt (t.amount); },
                                                 [&p, t] { setValue (p, ParamIDs::polyAmount, t.amount); } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::polyAmount, "AMOUNT" }, RackUnit::Knob { ParamIDs::polyAccent, "ACCENT" } };
        s.ladderTitle = "METERS";
        s.ladderMarks = { 1.0f, 0.75f, 0.5f, 0.25f, 0.0f };
        s.ladderLabels = { "7", "5", "3", "4", "0" };
        s.ladderReading = [&p]
        {
            const auto r = p.getPolymeterSettings();
            return r.playing() ? (float) r.activeMeters() / 4.0f : 0.0f;
        };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto r = p.getPolymeterSettings();
            const auto active = r.playing() ? r.activeMeters() : 0;
            juce::String meters;
            for (int j = 0; j < active; ++j)
                meters << (j > 0 ? "-" : "") << synth::polymeter::meters[(size_t) j];
            const auto end = drawNumber (g, active > 0 ? meters : juce::String ("0"), left.getTopLeft(), h);
            line (g, active > 1 ? "METERS" : active == 1 ? "PULSE" : "", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            const auto strikes = juce::jmax (0, p.getPolyStrikes());
            line (g, active > 0 ? juce::String (strikes) + " STRIKES" : juce::String (r.on ? "WAITING" : "RESTING"),
                  left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "AMOUNT " + textOf (p, ParamIDs::polyAmount), "CYCLE " + textOf (p, ParamIDs::polyCycle),
                                  "DENSITY " + textOf (p, ParamIDs::polyDensity), "ACCENT " + textOf (p, ParamIDs::polyAccent) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (37); };
    }
    // ORNAMENT (1.6.0): the notes ornamented so far in big digits, the last one and its style, the settings; the keys
    // set AMOUNT: GRACE, FLOURISH, BAROQUE; the ladder the newest ornamented note's move now (a step up or down).
    {
        auto& s = specs[38];
        s.name = "ORNAMENT";
        s.kind = "THE BAROQUE  HAND";
        s.onParameterIds = { ParamIDs::ornOn };
        s.powerTooltip = "ORNAMENT on or off: trills, mordents and turns in key on the notes you play, in time with the song. Click POWER (the word) or EDIT for its page";
        struct Stage { const char* name; float amount; const char* tip; };
        static constexpr Stage stages[] = { { "GRACE", 0.25f, "A quarter of the notes ornamented" },
                                            { "FLOURISH", 0.6f, "Most notes ornamented" },
                                            { "BAROQUE", 1.0f, "Every note ornamented" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& t = stages[k];
            s.keys[(size_t) k] = RackUnit::Key { t.name, t.tip,
                                                 [&p, t] { return std::abs (valueOf (p, ParamIDs::ornAmount) - t.amount) < 0.01f; },
                                                 [&p, t] { setValue (p, ParamIDs::ornAmount, t.amount); } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::ornAmount, "AMOUNT" }, RackUnit::Knob { ParamIDs::ornStyle, "STYLE" } };
        s.ladderTitle = "MOVE";
        s.ladderMarks = { 1.0f, 0.75f, 0.5f, 0.25f, 0.0f };
        s.ladderLabels = { "UP", "", "NOTE", "", "DOWN" };
        s.ladderReading = [&p]
        {
            const auto r = p.getOrnamentSettings();
            return r.ornamenting() ? juce::jlimit (0.0f, 1.0f, 0.5f + (float) p.getOrnamentNow() / 400.0f) : 0.5f;
        };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto r = p.getOrnamentSettings();
            const auto last = p.getOrnamentLast();
            const auto end = drawNumber (g, juce::String (r.ornamenting() ? juce::jmax (0, p.getOrnamentCount()) : 0), left.getTopLeft(), h);
            line (g, "ORNAMENTED", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            const auto lastText = last >= 0 && r.ornamenting()
                                ? synth::sirocco::keyNames[(last % 1000) % 12] + juce::String ((last % 1000) / 12 - 1) + " " + synth::ornament::styleNames[juce::jlimit (0, 2, last / 1000)]
                                : juce::String (r.on ? "WAITING" : "RESTING");
            line (g, lastText, left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "AMOUNT " + textOf (p, ParamIDs::ornAmount), "STYLE " + textOf (p, ParamIDs::ornStyle),
                                  "STEP " + textOf (p, ParamIDs::ornSpeed), synth::sirocco::keyNames[r.key] + " " + synth::arp::scaleNames[r.scale].toUpperCase() },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (38); };
    }

    // TRANCE GATE (1.7.0): the step playing in big digits and the pattern as a row of lights, the settings beside it;
    // the keys set MIX: PULSE, CHOP, SLICE; the ladder how open the gate is now.
    {
        auto& s = specs[39];
        s.name = "TRANCE GATE";
        s.kind = "THE STEPPED  GATE";
        s.onParameterIds = { ParamIDs::tgOn };
        s.powerTooltip = "TRANCE GATE on or off: the whole sound chopped in time with the song by a pattern of steps, the reverb "
                         "and echoes too. Click POWER (the word) or EDIT for its page and the pattern";
        struct Stage { const char* name; float mix; const char* tip; };
        static constexpr Stage stages[] = { { "PULSE", 0.4f, "A gentle pulse: the closed steps dip, not silent" },
                                            { "CHOP", 0.75f, "Most of the way: the closed steps well down" },
                                            { "SLICE", 1.0f, "All of it: the closed steps silent" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& t = stages[k];
            s.keys[(size_t) k] = RackUnit::Key { t.name, t.tip,
                                                 [&p, t] { return std::abs (valueOf (p, ParamIDs::tgMix) - t.mix) < 0.01f; },
                                                 [&p, t] { setValue (p, ParamIDs::tgMix, t.mix); } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::tgMix, "MIX" }, RackUnit::Knob { ParamIDs::tgGate, "GATE" } };
        s.ladderTitle = "OPEN";
        s.ladderMarks = { 1.0f, 0.75f, 0.5f, 0.25f, 0.0f };
        s.ladderLabels = { "OPEN", "", "", "", "SHUT" };
        s.ladderReading = [&p]
        {
            const auto& fx = p.getTranceGate();
            return p.getTranceGateSettings().on && ! fx.isResting() ? 0.5f * (fx.getLevel (0) + fx.getLevel (1)) : 1.0f;
        };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto settings = p.getTranceGateSettings();
            const auto& fx = p.getTranceGate();
            const auto step = fx.getStep();
            const auto end = drawNumber (g, juce::String (step >= 0 ? step + 1 : 0), left.getTopLeft(), h);
            line (g, "/" + juce::String (settings.length) + " STEP", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            // The pattern as a row of lights (the step playing brightest).
            auto lights = left.withTop (left.getY() + h * 1.15f).withHeight (h * 0.3f);
            const auto n = juce::jlimit (1, 32, settings.length);
            const auto w = lights.getWidth() / (float) n;
            for (int k = 0; k < n; ++k)
            {
                const auto level = valueOf (p, ParamIDs::tgStep (0, k).toRawUTF8());
                g.setColour (juce::Colour (0xffff3d6e).withAlpha (k == step ? 1.0f : 0.15f + 0.5f * level));
                g.fillRect (lights.getX() + w * k + w * 0.15f, lights.getBottom() - lights.getHeight() * juce::jmax (0.15f, level),
                            w * 0.7f, lights.getHeight() * juce::jmax (0.15f, level));
            }
            column (g, content, { "MIX " + textOf (p, ParamIDs::tgMix), "STEP " + textOf (p, ParamIDs::tgDivision),
                                  "GATE " + textOf (p, ParamIDs::tgGate), "SWING " + textOf (p, ParamIDs::tgSwing) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (39); };
    }

    // TALKBACK (1.9.0): the answers so far in big digits, what it's doing, the settings; the keys set AMOUNT: REPLY,
    // ANSWER, CONVERSE; the ladder the drum's pitch now against its centre.
    {
        auto& s = specs[40];
        s.name = "TALKBACK";
        s.kind = "THE TALKING  DRUM";
        s.onParameterIds = { ParamIDs::talkOn };
        s.powerTooltip = "TALKBACK on or off: a talking drum answers each phrase you play on the next bar line, following its rise "
                         "and fall. Click POWER (the word) or EDIT for its page";
        struct Stage { const char* name; float amount; const char* tip; };
        static constexpr Stage stages[] = { { "REPLY", 0.25f, "Now and then: half your phrases answered" },
                                            { "ANSWER", 0.5f, "Every phrase answered, plainly" },
                                            { "CONVERSE", 1.0f, "Every phrase, and the drummer's own flams, tags and bigger bends" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& t = stages[k];
            s.keys[(size_t) k] = RackUnit::Key { t.name, t.tip,
                                                 [&p, t] { return std::abs (valueOf (p, ParamIDs::talkAmount) - t.amount) < 0.01f; },
                                                 [&p, t] { setValue (p, ParamIDs::talkAmount, t.amount); } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::talkAmount, "AMOUNT" }, RackUnit::Knob { ParamIDs::talkBend, "BEND" } };
        s.ladderTitle = "PITCH";
        s.ladderMarks = { 1.0f, 0.75f, 0.5f, 0.25f, 0.0f };
        s.ladderLabels = { "+12", "+6", "0", "-6", "-12" };
        s.ladderReading = [&p]
        {
            return p.getTalkBackSettings().on ? juce::jlimit (0.0f, 1.0f, 0.5f + p.getTalkBack().getPitchNow() / 24.0f) : 0.5f;
        };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto& fx = p.getTalkBack();
            const auto end = drawNumber (g, juce::String (fx.getAnswers()), left.getTopLeft(), h);
            line (g, "ANSWERS", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            line (g, ! p.getTalkBackSettings().on ? "OFF" : fx.isAnswering() ? "ANSWERING" : "LISTENING",
                  left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "AMOUNT " + textOf (p, ParamIDs::talkAmount), "WAIT " + textOf (p, ParamIDs::talkWait),
                                  "BEND " + textOf (p, ParamIDs::talkBend), "PITCH " + textOf (p, ParamIDs::talkPitch) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (40); };
    }

    // CARTRIDGE (1.10.0): the notes in the chip in big digits, the stage reached, the settings; the keys set AMOUNT:
    // BLEEP (tuned, taking turns), CHIP (the crunch), GAME OVER (the frames and glitches); the ladder AMOUNT by stage.
    {
        auto& s = specs[41];
        s.name = "CARTRIDGE";
        s.kind = "THE SOUND  CHIP";
        s.onParameterIds = { ParamIDs::cartOn };
        s.powerTooltip = "CARTRIDGE on or off: the synth forced through an old game console's sound chip: its tuning, chords taken "
                         "in turns, its crunch, its frames and glitches. Click POWER (the word) or EDIT for its page";
        struct Stage { const char* name; float amount; const char* tip; };
        static constexpr Stage stages[] = { { "BLEEP", 0.35f, "The chip's tuning, and chords played one note at a time in time with the song" },
                                            { "CHIP", 0.6f, "...and the chip's coarse output" },
                                            { "GAME OVER", 1.0f, "Every limit: the notes at 60 Hz frames, a few channels, the cartridge glitching" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& t = stages[k];
            s.keys[(size_t) k] = RackUnit::Key { t.name, t.tip,
                                                 [&p, t] { return std::abs (valueOf (p, ParamIDs::cartAmount) - t.amount) < 0.01f; },
                                                 [&p, t] { setValue (p, ParamIDs::cartAmount, t.amount); } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::cartAmount, "AMOUNT" }, RackUnit::Knob { ParamIDs::cartCrunch, "CRUNCH" } };
        s.ladderTitle = "STAGE";
        s.ladderMarks = { 1.0f, synth::cartridge::framesFrom, 0.5f, synth::cartridge::arpFrom, 0.0f };
        s.ladderLabels = { "4", "3", "2", "1", "OFF" };
        s.ladderReading = [&p]
        {
            const auto c = p.getCartridgeSettings();
            return c.active() ? c.amount : 0.0f;
        };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto c = p.getCartridgeSettings();
            const auto notes = c.active() ? juce::jmax (0, p.getCartridgeNotes()) : 0;
            const auto end = drawNumber (g, juce::String (notes), left.getTopLeft(), h);
            line (g, "NOTES", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            line (g, ! c.on ? "OFF" : ! c.active() ? "RESTING" : c.frames() ? "60 HZ FRAMES" : c.amount >= 0.5f ? "CRUNCH"
                     : c.turns() ? "TAKING TURNS" : "TUNED",
                  left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "AMOUNT " + textOf (p, ParamIDs::cartAmount), "RATE " + textOf (p, ParamIDs::cartRate),
                                  "CHANNELS " + textOf (p, ParamIDs::cartChannels), "GLITCHES " + juce::String (p.getCartridge().getGlitches()) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (41); };
    }

    // SCRATCH (HARDWIRED): the moves so far in big digits, the move playing, the settings; the keys set AMOUNT: FILLS
    // (a fill every other bar), CUTS (the end of every bar), BATTLE (whole bars); the ladder how much is taken.
    {
        auto& s = specs[42];
        s.name = "SCRATCH";
        s.kind = "THE  TURNTABLE";
        s.onParameterIds = { ParamIDs::scratchOn };
        s.powerTooltip = "SCRATCH on or off: a turntablist cutting up what you just played, in time with the song. "
                         "Click POWER (the word) or EDIT for its page";
        struct Stage { const char* name; float amount; const char* tip; };
        static constexpr Stage stages[] = { { "FILLS", 0.3f, "A scratch fill on the last beat of every other bar, rewinding into the bar line" },
                                            { "CUTS", 0.6f, "The last two beats of every bar cut up" },
                                            { "BATTLE", 1.0f, "Whole bars scratched: the DJ takes over" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& t = stages[k];
            s.keys[(size_t) k] = RackUnit::Key { t.name, t.tip,
                                                 [&p, t] { return std::abs (valueOf (p, ParamIDs::scratchAmount) - t.amount) < 0.01f; },
                                                 [&p, t] { setValue (p, ParamIDs::scratchAmount, t.amount); } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::scratchAmount, "AMOUNT" }, RackUnit::Knob { ParamIDs::scratchDirt, "DIRT" } };
        s.ladderTitle = "TAKEN";
        s.ladderMarks = { 1.0f, 0.75f, 0.5f, 0.25f, 0.0f };
        s.ladderLabels = { "ALL", "3/4", "1/2", "1/4", "0" };
        s.ladderReading = [&p]
        {
            const auto sc = p.getScratchSettings();
            if (! sc.on)
                return 0.0f;
            const auto a = effects::Scratch::sixteenthsFor (sc.amount, 0), b = effects::Scratch::sixteenthsFor (sc.amount, 1);
            return (float) (a + b) / 32.0f;
        };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto& fx = p.getScratch();
            const auto sc = p.getScratchSettings();
            const auto end = drawNumber (g, juce::String (fx.getMoveCount()), left.getTopLeft(), h);
            line (g, "MOVES", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            const auto move = sc.on ? fx.getMoveNow() : -1;
            line (g, ! sc.on ? juce::String ("OFF") : move >= 0 ? effects::Scratch::moveNames[move] : juce::String ("LISTENING"),
                  left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "AMOUNT " + textOf (p, ParamIDs::scratchAmount), "STROKE " + textOf (p, ParamIDs::scratchStroke),
                                  "DIRT " + textOf (p, ParamIDs::scratchDirt), "MIX " + textOf (p, ParamIDs::scratchMix) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (42); };
    }

    // FLIP (HARDWIRED): the pads played so far in big digits, how this bar flips, the settings; the keys set AMOUNT:
    // TAG (a stutter every other bar), FLIP (the end of every bar), CHOP SHOP (whole bars); the ladder how much is taken.
    {
        auto& s = specs[43];
        s.name = "FLIP";
        s.kind = "THE  SAMPLER";
        s.onParameterIds = { ParamIDs::flipOn };
        s.powerTooltip = "FLIP on or off: a 90s sampler catching a beat of what you just played and flipping it on the pads, "
                         "in time with the song. Click POWER (the word) or EDIT for its page";
        struct Stage { const char* name; float amount; const char* tip; };
        static constexpr Stage stages[] = { { "TAG", 0.3f, "A stutter into the bar line every other bar" },
                                            { "FLIP", 0.6f, "The last two beats of every bar flipped" },
                                            { "CHOP SHOP", 1.0f, "Whole bars flipped: looped, pitched, reversed, re-chopped" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& t = stages[k];
            s.keys[(size_t) k] = RackUnit::Key { t.name, t.tip,
                                                 [&p, t] { return std::abs (valueOf (p, ParamIDs::flipAmount) - t.amount) < 0.01f; },
                                                 [&p, t] { setValue (p, ParamIDs::flipAmount, t.amount); } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::flipAmount, "AMOUNT" }, RackUnit::Knob { ParamIDs::flipCrunch, "CRUNCH" } };
        s.ladderTitle = "TAKEN";
        s.ladderMarks = { 1.0f, 0.75f, 0.5f, 0.25f, 0.0f };
        s.ladderLabels = { "ALL", "3/4", "1/2", "1/4", "0" };
        s.ladderReading = [&p]
        {
            const auto f = p.getFlipSettings();
            if (! f.on)
                return 0.0f;
            return (float) (effects::Flip::sixteenthsFor (f.amount, 0) + effects::Flip::sixteenthsFor (f.amount, 1)) / 32.0f;
        };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto& fx = p.getFlip();
            const auto f = p.getFlipSettings();
            const auto end = drawNumber (g, juce::String (fx.getFlips()), left.getTopLeft(), h);
            line (g, "PADS", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            const auto kind = f.on ? fx.getKindNow() : -1;
            line (g, ! f.on ? juce::String ("OFF") : kind >= 0 ? effects::Flip::flipNames[kind] : juce::String ("LISTENING"),
                  left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "AMOUNT " + textOf (p, ParamIDs::flipAmount), "PITCH " + textOf (p, ParamIDs::flipPitch),
                                  "CRUNCH " + textOf (p, ParamIDs::flipCrunch), "PUMP " + textOf (p, ParamIDs::flipPump) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (43); };
    }
    // RELENTLESS (1.42.0): the strikes so far in big digits, the step in the cycle, its settings; the keys set AMOUNT:
    // LANDINGS, PUSH, MARCH (a tier each); the ladder the tiers in.
    {
        auto& s = specs[44];
        s.name = "RELENTLESS";
        s.kind = "THE MACHINE  MARCH";
        s.onParameterIds = { ParamIDs::relentlessOn };
        s.powerTooltip = "RELENTLESS on or off: the held notes struck again in a limping march, locked to the bar. Click POWER (the word) or EDIT for its page";
        struct Stage { const char* name; float amount; const char* tip; };
        static constexpr Stage stages[] = { { "LANDINGS", 0.2f, "Only the landings: the bar's heavy strikes" },
                                            { "PUSH", 0.5f, "The landings and the strike pushing into each" },
                                            { "MARCH", 1.0f, "Every strike of the pattern" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& t = stages[k];
            s.keys[(size_t) k] = RackUnit::Key { t.name, t.tip,
                                                 [&p, t] { return synth::relentless::tiersAt (valueOf (p, ParamIDs::relentlessAmount)) == synth::relentless::tiersAt (t.amount); },
                                                 [&p, t] { setValue (p, ParamIDs::relentlessAmount, t.amount); } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::relentlessAmount, "AMOUNT" }, RackUnit::Knob { ParamIDs::relentlessLift, "LIFT" } };
        s.ladderTitle = "TIERS";
        s.ladderMarks = { 1.0f, 0.667f, 0.333f };
        s.ladderLabels = { "ALL", "PUSH", "LAND" };
        s.ladderReading = [&p]
        {
            const auto r = p.getRelentlessSettings();
            return r.on ? (float) r.tiers() / 3.0f : 0.0f;
        };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto r = p.getRelentlessSettings();
            const auto step = r.playing() ? p.getRelentlessStep() : -1;
            const auto end = drawNumber (g, step >= 0 ? juce::String (step + 1) : juce::String ("--"), left.getTopLeft(), h);
            line (g, "/16", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            line (g, r.playing() ? "MARCHING " + synth::relentless::patternNames[r.pattern] : "STANDING BY",
                  left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "AMOUNT " + textOf (p, ParamIDs::relentlessAmount), "PATTERN " + textOf (p, ParamIDs::relentlessPattern),
                                  "STEP " + textOf (p, ParamIDs::relentlessDivision), "LIFT " + textOf (p, ParamIDs::relentlessLift) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (44); };
    }
    // CLOSING IN (1.51.0): how near the hunter is in big digits, its settings; the keys set AMOUNT: STALK, HUNT, KILL;
    // the ladder how near it is now.
    {
        auto& s = specs[45];
        s.name = "CLOSING IN";
        s.kind = "THE HUNTER  APPROACH";
        s.onParameterIds = { ParamIDs::closeOn };
        s.powerTooltip = "CLOSING IN on or off: a hunter's copy of your sound creeping nearer through each cycle, striking on the bar line. Click POWER (the word) or EDIT for its page";
        struct Stage { const char* name; float amount; const char* tip; };
        static constexpr Stage stages[] = { { "STALK", 0.35f, "The hunter far off: a muffled shadow behind you" },
                                            { "HUNT", 0.7f, "The hunter close: it takes the space as it comes" },
                                            { "KILL", 1.0f, "The hunter upon you, striking hard on the bar line" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& t = stages[k];
            s.keys[(size_t) k] = RackUnit::Key { t.name, t.tip,
                                                 [&p, t] { return std::abs (valueOf (p, ParamIDs::closeAmount) - t.amount) < 0.01f; },
                                                 [&p, t] { setValue (p, ParamIDs::closeAmount, t.amount); } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::closeAmount, "AMOUNT" }, RackUnit::Knob { ParamIDs::closeGrowl, "GROWL" } };
        s.ladderTitle = "NEAR";
        s.ladderMarks = { 1.0f, 0.5f, 0.0f };
        s.ladderLabels = { "UPON", "HALF", "FAR" };
        s.ladderReading = [&p]
        {
            const auto& c = p.getClosingIn();
            return p.getClosingInSettings().on ? c.getAmount() * c.getNearness() : 0.0f;
        };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto& c = p.getClosingIn();
            const auto on = p.getClosingInSettings().on;
            const auto nearPct = on ? juce::roundToInt (100.0f * c.getAmount() * c.getNearness()) : -1;
            const auto end = drawNumber (g, nearPct >= 0 ? juce::String (nearPct) : juce::String ("--"), left.getTopLeft(), h);
            line (g, "%", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            line (g, ! on ? juce::String ("OFF") : c.getAmount() < 0.001f ? juce::String ("IN THE WINGS")
                                                 : c.getSide() < 0 ? juce::String ("FROM THE LEFT") : juce::String ("FROM THE RIGHT"),
                  left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "AMOUNT " + textOf (p, ParamIDs::closeAmount), "LENGTH " + textOf (p, ParamIDs::closeLength),
                                  "GROWL " + textOf (p, ParamIDs::closeGrowl), "STRIKE " + textOf (p, ParamIDs::closeStrike) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (45); };
    }
    // BLOODRUSH (1.56.0): the step in the cycle in big digits, its settings; the keys set AMOUNT: OFFBEATS, GROOVE,
    // RUSH (a tier each); the ladder the tiers in.
    {
        auto& s = specs[46];
        s.name = "BLOODRUSH";
        s.kind = "THE CLUB  RUSH";
        s.onParameterIds = { ParamIDs::rushOn };
        s.powerTooltip = "BLOODRUSH on or off: the held notes struck again in swung house and rave rhythms, in time with the song. Click POWER (the word) or EDIT for its page";
        struct Stage { const char* name; float amount; const char* tip; };
        static constexpr Stage stages[] = { { "OFFBEATS", 0.3f, "Only the first tier: the offbeats" },
                                            { "GROOVE", 0.6f, "The offbeats and the pattern's groove" },
                                            { "RUSH", 1.0f, "Every strike of the pattern" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& t = stages[k];
            s.keys[(size_t) k] = RackUnit::Key { t.name, t.tip,
                                                 [&p, t] { return synth::bloodrush::tiersAt (valueOf (p, ParamIDs::rushAmount)) == synth::bloodrush::tiersAt (t.amount); },
                                                 [&p, t] { setValue (p, ParamIDs::rushAmount, t.amount); } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::rushAmount, "AMOUNT" }, RackUnit::Knob { ParamIDs::rushSwing, "SWING" } };
        s.ladderTitle = "TIERS";
        s.ladderMarks = { 1.0f, 0.667f, 0.333f };
        s.ladderLabels = { "RUSH", "GROOVE", "OFF" };
        s.ladderReading = [&p]
        {
            const auto r = p.getBloodrushSettings();
            return r.on ? (float) r.tiers() / 3.0f : 0.0f;
        };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto r = p.getBloodrushSettings();
            const auto step = r.playing() ? p.getBloodrushStep() : -1;
            const auto end = drawNumber (g, step >= 0 ? juce::String (step + 1) : juce::String ("--"), left.getTopLeft(), h);
            line (g, "/16", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            line (g, ! r.on ? juce::String ("OFF") : r.playing() ? "RUSHING " + synth::bloodrush::patternNames[r.pattern] : juce::String ("WAITING"),
                  left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "AMOUNT " + textOf (p, ParamIDs::rushAmount), "PATTERN " + textOf (p, ParamIDs::rushPattern),
                                  "STEP " + textOf (p, ParamIDs::rushDivision), "SWING " + textOf (p, ParamIDs::rushSwing) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (46); };
    }

    // DUST (1.63.0, BALANCE): the share of notes going in big digits; the keys pick a share.
    {
        auto& s = specs[47];
        s.name = "DUST";
        s.kind = "HALF OF EVERYTHING  CRUMBLE";
        s.onParameterIds = { ParamIDs::dustOn };
        s.powerTooltip = "DUST on or off: a share of the notes you play crumble away to dust on the song's grid lines, half at full. Click POWER (the word) or EDIT for its page";
        struct Stage { const char* name; float amount; const char* tip; };
        static constexpr Stage stages[] = { { "FEW", 0.3f, "About one note in seven goes" },
                                            { "MANY", 0.6f, "About three notes in ten go" },
                                            { "HALF", 1.0f, "Half of the notes go" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& t = stages[k];
            s.keys[(size_t) k] = RackUnit::Key { t.name, t.tip,
                                                 [&p, t] { return std::abs (valueOf (p, ParamIDs::dustAmount) - t.amount) < 0.01f; },
                                                 [&p, t] { setValue (p, ParamIDs::dustAmount, t.amount); } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::dustAmount, "AMOUNT" }, RackUnit::Knob { ParamIDs::dustCrumble, "CRUMBLE" } };
        s.ladderTitle = "GONE";
        s.ladderMarks = { 1.0f, 0.6f, 0.3f };
        s.ladderLabels = { "HALF", "MANY", "FEW" };
        s.ladderReading = [&p]
        {
            const auto r = p.getDustSettings();
            return r.on ? juce::jlimit (0.0f, 1.0f, r.amount) : 0.0f;
        };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto r = p.getDustSettings();
            const auto end = drawNumber (g, r.on ? juce::String (juce::roundToInt (100.0f * r.share())) : juce::String ("--"), left.getTopLeft(), h);
            line (g, "% GO", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            line (g, ! r.on ? juce::String ("OFF") : p.getDustCrumbling() > 0 ? juce::String ("CRUMBLING ") + juce::String (p.getDustCrumbling())
                                                                                : r.playing() ? juce::String ("WAITING") : juce::String ("AT REST"),
                  left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "AMOUNT " + textOf (p, ParamIDs::dustAmount), "WHEN " + textOf (p, ParamIDs::dustWhen),
                                  "CRUMBLE " + textOf (p, ParamIDs::dustCrumble), "ASH " + textOf (p, ParamIDs::dustAsh) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (47); };
    }

    // SEVEN SEALS (1.64.0, RAPTURE): the seals opened in big digits and the one opening now; the keys open three, five, all.
    {
        auto& s = specs[48];
        s.name = "SEVEN SEALS";
        s.kind = "THE END OF THE WORLD  STAGES";
        s.onParameterIds = { ParamIDs::sealsOn };
        s.powerTooltip = "SEVEN SEALS on or off: seven stages of the end of the world (rumble, darkness, quake, trumpets, choir, storm, judgment) opened one at a time as AMOUNT rises. Click POWER (the word) or EDIT for its page";
        struct Stage { const char* name; float amount; const char* tip; };
        static constexpr Stage stages[] = { { "OMEN", 3.0f / 7.0f, "Three seals open: the rumble, the darkness, the quake" },
                                            { "WRATH", 5.0f / 7.0f, "Five seals open: the trumpets and the choir join" },
                                            { "JUDGMENT", 1.0f, "All seven open: the storm and the judgment" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& t = stages[k];
            s.keys[(size_t) k] = RackUnit::Key { t.name, t.tip,
                                                 [&p, t] { return std::abs (valueOf (p, ParamIDs::sealsAmount) - t.amount) < 0.01f; },
                                                 [&p, t] { setValue (p, ParamIDs::sealsAmount, t.amount); } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::sealsAmount, "AMOUNT" }, RackUnit::Knob { ParamIDs::sealsStorm, "STORM" } };
        s.ladderTitle = "SEALS";
        s.ladderMarks = { 1.0f, 5.0f / 7.0f, 3.0f / 7.0f };
        s.ladderLabels = { "7", "5", "3" };
        s.ladderReading = [&p]
        {
            const auto r = p.getSevenSealsSettings();
            return r.on ? juce::jlimit (0.0f, 1.0f, p.getSevenSeals().getAmount()) : 0.0f;
        };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto r = p.getSevenSealsSettings();
            const auto open = r.on ? effects::SevenSeals::sealsOpen (r.amount) : 0;
            const auto end = drawNumber (g, r.on ? juce::String (open) : juce::String ("--"), left.getTopLeft(), h);
            line (g, "/ 7", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            line (g, ! r.on ? juce::String ("OFF") : open == 0 ? juce::String ("SEALED") : effects::SevenSeals::sealNames[open - 1],
                  left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "AMOUNT " + textOf (p, ParamIDs::sealsAmount), "DARK " + textOf (p, ParamIDs::sealsDark),
                                  "STORM " + textOf (p, ParamIDs::sealsStorm), "THUNDER " + textOf (p, ParamIDs::sealsThunder) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (48); };
    }

    // SIDEKICK (1.67.0, ARCHETYPE): the steps in big digits and the note playing; the keys bring in the strongest, most, all.
    {
        auto& s = specs[49];
        s.name = "SIDEKICK";
        s.kind = "ACID PARTNER  16 STEPS";
        s.onParameterIds = { ParamIDs::kickOn };
        s.powerTooltip = "SIDEKICK on or off: a partner's acid line in sixteenths on the notes you hold, in time with the song. Click POWER (the word) or EDIT for its page";
        struct Stage { const char* name; float amount; const char* tip; };
        static constexpr Stage stages[] = { { "BACKUP", 0.2f, "The strongest steps only: the line's backbone" },
                                            { "TEAM-UP", 0.5f, "Most of the line" },
                                            { "FULL POWER", 1.0f, "All 16 steps" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& t = stages[k];
            s.keys[(size_t) k] = RackUnit::Key { t.name, t.tip,
                                                 [&p, t] { return std::abs (valueOf (p, ParamIDs::kickAmount) - t.amount) < 0.01f; },
                                                 [&p, t] { setValue (p, ParamIDs::kickAmount, t.amount); } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::kickAmount, "AMOUNT" }, RackUnit::Knob { ParamIDs::kickResonance, "RESONANCE" } };
        s.ladderTitle = "STEPS";
        s.ladderMarks = { 1.0f, 2.0f / 3.0f, 1.0f / 3.0f };
        s.ladderLabels = { "16", "MOST", "1ST" };
        s.ladderReading = [&p]
        {
            const auto r = p.getSidekickSettings();
            return r.on ? juce::jlimit (0.0f, 1.0f, r.amount) : 0.0f;
        };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto r = p.getSidekickSettings();
            using K = effects::Sidekick;
            const auto tiers = r.on ? K::tiersAt (r.amount) : 0;
            int in = 0;
            for (int k = 0; k < K::numSteps; ++k)
                if (const auto& st = K::stepOf (r.pattern, k); st.note >= 0 && st.tier <= tiers)
                    ++in;
            const auto end = drawNumber (g, r.on ? juce::String (in) : juce::String ("--"), left.getTopLeft(), h);
            line (g, "/ 16", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            line (g, ! r.on ? juce::String ("OFF") : K::patternNames[juce::jlimit (0, 3, r.pattern)],
                  left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "AMOUNT " + textOf (p, ParamIDs::kickAmount), "CUTOFF " + textOf (p, ParamIDs::kickCutoff),
                                  "RES " + textOf (p, ParamIDs::kickResonance), "LEVEL " + textOf (p, ParamIDs::kickLevel) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (49); };
    }

    // WAR DRUMS (1.71.0, LOST WORLD): how near the circle is in big digits and the stage; the keys bring it from far off
    // to the chase.
    {
        auto& s = specs[50];
        s.name = "WAR DRUMS";
        s.kind = "DRUM CIRCLE  16 STEPS";
        s.onParameterIds = { ParamIDs::warOn };
        s.powerTooltip = "WAR DRUMS on or off: a ritual drum circle under what you play, coming nearer, in time with the song. Click POWER (the word) or EDIT for its page";
        struct Stage { const char* name; float amount; const char* tip; };
        static constexpr Stage stages[] = { { "DISTANT", 0.25f, "The strongest beats only, far off through the jungle" },
                                            { "NEARER", 0.55f, "More drums, closer and brighter" },
                                            { "THE CHASE", 1.0f, "The whole circle, on top of you" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& t = stages[k];
            s.keys[(size_t) k] = RackUnit::Key { t.name, t.tip,
                                                 [&p, t] { return std::abs (valueOf (p, ParamIDs::warAmount) - t.amount) < 0.01f; },
                                                 [&p, t] { setValue (p, ParamIDs::warAmount, t.amount); } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::warAmount, "AMOUNT" }, RackUnit::Knob { ParamIDs::warSpace, "SPACE" } };
        s.ladderTitle = "NEAR";
        s.ladderMarks = { 1.0f, 2.0f / 3.0f, 1.0f / 3.0f };
        s.ladderLabels = { "CHASE", "NEARER", "FAR" };
        s.ladderReading = [&p]
        {
            const auto r = p.getWarDrumsSettings();
            return r.on ? juce::jlimit (0.0f, 1.0f, p.getWarDrums().getNearness()) : 0.0f;
        };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto r = p.getWarDrumsSettings();
            using W = effects::WarDrums;
            const auto tiers = r.on ? W::tiersAt (r.amount) : 0;
            const auto end = drawNumber (g, r.on ? juce::String (juce::roundToInt (p.getWarDrums().getNearness() * 100.0f)) : juce::String ("--"), left.getTopLeft(), h);
            line (g, "% NEAR", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            line (g, ! r.on ? juce::String ("OFF") : tiers == 0 ? juce::String ("SILENT") : tiers == 1 ? juce::String ("DISTANT") : tiers == 2 ? juce::String ("NEARER") : juce::String ("THE CHASE"),
                  left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "AMOUNT " + textOf (p, ParamIDs::warAmount), W::patternNames[juce::jlimit (0, 3, r.pattern)],
                                  "SPACE " + textOf (p, ParamIDs::warSpace), "LEVEL " + textOf (p, ParamIDs::warLevel) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (50); };
    }

    // ICE AND FIRE (1.73.0, SEVEN KINGDOMS): how far the sound has frozen or burned in big digits and the side; the keys
    // set how far.
    {
        auto& s = specs[51];
        s.name = "ICE AND FIRE";
        s.kind = "FREEZE  OR  BURN";
        s.onParameterIds = { ParamIDs::icefireOn };
        s.powerTooltip = "ICE AND FIRE on or off: the sound freezes or burns as AMOUNT rises. Click POWER (the word) or EDIT for its page";
        struct Stage { const char* name; float amount; const char* tip; };
        static constexpr Stage stages[] = { { "CHILL", 0.3f, "A touch: ICE a little thinner and glassier, FIRE a little warmer" },
                                            { "TEMPER", 0.6f, "Halfway: ICE's frozen cloud and cracks, FIRE's drive, roar and pops" },
                                            { "INFERNO", 1.0f, "All the way: frozen solid, or burning" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& t = stages[k];
            s.keys[(size_t) k] = RackUnit::Key { t.name, t.tip,
                                                 [&p, t] { return std::abs (valueOf (p, ParamIDs::icefireAmount) - t.amount) < 0.01f; },
                                                 [&p, t] { setValue (p, ParamIDs::icefireAmount, t.amount); } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::icefireAmount, "AMOUNT" }, RackUnit::Knob { ParamIDs::icefireAir, "AIR" } };
        s.ladderTitle = "HEAT";
        s.ladderMarks = { 1.0f, 0.5f, 0.0f };
        s.ladderLabels = { "FIRE", "", "ICE" };
        s.ladderReading = [&p]
        {
            const auto r = p.getIceFireSettings();
            return r.on ? juce::jlimit (0.0f, 1.0f, 0.5f + 0.5f * p.getIceFire().getHeat()) : 0.5f;
        };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto r = p.getIceFireSettings();
            using I = effects::IceFire;
            const auto heat = r.on ? p.getIceFire().getHeat() : 0.0f;
            const auto end = drawNumber (g, r.on ? juce::String (juce::roundToInt (std::abs (heat) * 100.0f)) : juce::String ("--"), left.getTopLeft(), h);
            line (g, "%", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            line (g, ! r.on ? juce::String ("OFF") : r.side == 0 ? juce::String ("FROZEN") : juce::String ("BURNING"),
                  left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "SIDE " + I::sideNames[juce::jlimit (0, 1, r.side)], "AMOUNT " + textOf (p, ParamIDs::icefireAmount),
                                  "AIR " + textOf (p, ParamIDs::icefireAir), "CRACKLE " + textOf (p, ParamIDs::icefireCrackle) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (51); };
    }

    // ZERO G (1.74.0, OASIS): how weightless the sound is now in big digits, the semitones risen and the landings; the
    // keys set how much of each cycle floats.
    {
        auto& s = specs[52];
        s.name = "ZERO G";
        s.kind = "FLOAT  AND  LAND";
        s.onParameterIds = { ParamIDs::zerogOn };
        s.powerTooltip = "ZERO G on or off: the sound floats at the end of every cycle and lands on the bar line. Click POWER (the word) or EDIT for its page";
        struct Stage { const char* name; float amount; const char* tip; };
        static constexpr Stage stages[] = { { "HOVER", 0.25f, "A short float before each landing" },
                                            { "DRIFT", 0.6f, "Most of the cycle's second half floats" },
                                            { "ORBIT", 1.0f, "The whole second half floats, as high as RISE goes" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& t = stages[k];
            s.keys[(size_t) k] = RackUnit::Key { t.name, t.tip,
                                                 [&p, t] { return std::abs (valueOf (p, ParamIDs::zerogAmount) - t.amount) < 0.01f; },
                                                 [&p, t] { setValue (p, ParamIDs::zerogAmount, t.amount); } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::zerogAmount, "AMOUNT" }, RackUnit::Knob { ParamIDs::zerogRise, "RISE" } };
        s.ladderTitle = "FLOAT";
        s.ladderMarks = { 1.0f, 0.5f, 0.0f };
        s.ladderLabels = { "ZERO G", "", "GROUND" };
        s.ladderReading = [&p] { return p.getZeroGSettings().on ? p.getZeroG().getWeightless() : 0.0f; };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto r = p.getZeroGSettings();
            using Z = effects::ZeroG;
            const auto& fx = p.getZeroG();
            const auto end = drawNumber (g, r.on ? juce::String (juce::roundToInt (fx.getWeightless() * 100.0f)) : juce::String ("--"), left.getTopLeft(), h);
            line (g, "%", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            line (g, ! r.on ? juce::String ("OFF") : fx.getWeightless() > 0.05f ? juce::String ("FLOATING") : juce::String ("GROUNDED"),
                  left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { "CYCLE " + Z::cycleNames[juce::jlimit (0, 2, r.cycle)], "AMOUNT " + textOf (p, ParamIDs::zerogAmount),
                                  "RISE +" + juce::String (fx.getLift(), 1) + " ST", "LANDINGS " + juce::String (fx.getLandings()) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (52); };
    }

    // RESLEEVE (1.75.0, AERIUM): the sleeve now in big letters, the turn's bars and the swaps; the keys set AMOUNT
    // (how often and how far).
    {
        auto& s = specs[53];
        s.name = "RESLEEVE";
        s.kind = "NEW  BODY  EACH  TURN";
        s.onParameterIds = { ParamIDs::resleeveOn };
        s.powerTooltip = "RESLEEVE on or off: the same notes jump into a new sleeve at each turn, in time with the song. Click POWER (the word) or EDIT for its page";
        struct Stage { const char* name; float amount; const char* tip; };
        static constexpr Stage stages[] = { { "STACK", 0.25f, "A new sleeve every 4 bars, gently" },
                                            { "SLEEVE", 0.55f, "A new sleeve every 2 bars" },
                                            { "ENVOY", 1.0f, "A new sleeve every bar, as far as they go" } };
        for (int k = 0; k < 3; ++k)
        {
            const auto& t = stages[k];
            s.keys[(size_t) k] = RackUnit::Key { t.name, t.tip,
                                                 [&p, t] { return std::abs (valueOf (p, ParamIDs::resleeveAmount) - t.amount) < 0.01f; },
                                                 [&p, t] { setValue (p, ParamIDs::resleeveAmount, t.amount); } };
        }
        s.knobs = { RackUnit::Knob { ParamIDs::resleeveAmount, "AMOUNT" }, RackUnit::Knob { ParamIDs::resleevePitch, "PITCH" } };
        s.ladderTitle = "DEPTH";
        s.ladderMarks = { 1.0f, 0.5f, 0.0f };
        s.ladderLabels = { "FAR", "", "SELF" };
        s.ladderReading = [&p] { return p.getResleeveSettings().on ? p.getResleeve().getDepth() : 0.0f; };
        s.paintReadout = [&p] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto h = left.getHeight() * 0.56f;
            const auto r = p.getResleeveSettings();
            using R = effects::Resleeve;
            const auto& fx = p.getResleeve();
            const auto end = drawNumber (g, r.on ? juce::String (fx.getSwaps()) : juce::String ("--"), left.getTopLeft(), h);
            line (g, "SWAPS", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            line (g, ! r.on ? juce::String ("OFF") : R::sleeveNames[juce::jlimit (0, R::numSleeves - 1, fx.getSleeve())],
                  left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { R::countNames[juce::jlimit (0, 2, r.sleeves)], "AMOUNT " + textOf (p, ParamIDs::resleeveAmount),
                                  "EVERY " + juce::String (fx.getBarsEvery()) + (fx.getBarsEvery() == 1 ? " BAR" : " BARS"),
                                  "PITCH " + textOf (p, ParamIDs::resleevePitch) },
                    content.getHeight() * 0.16f);
        };
        s.onEdit = [openPage] { openPage (53); };
    }

    // The SIGNATURE slot (0.58.0, the owner's design): ECHOES, CRACKLE, DOWNPOUR and SIROCCO take turns in the fourth
    // place; the small screen under EDIT names the one shown (and how many others are on) and picks another.
    for (int k = 0; k < signatureNames().size(); ++k)
    {
        auto& s = specs[(size_t) (3 + k)];
        s.number = 4;
        s.series = "PR7-K SERIES  SIGNATURE";
        s.footTitle = "SIGNATURE";
        s.footText = [&p, k]
        {
            int others = 0;
            for (int j = 0; j < signatureNames().size(); ++j)
                others += j != k && signatureOn (p, j) ? 1 : 0;
            return signatureNames()[k] + (others > 0 ? " +" + juce::String (others) : juce::String());
        };
        s.onFootClick = chooseSignature;
    }
    return specs;
}

//==============================================================================
std::array<RackUnit::Spec, 5> makeInsertSpecs (ParagonX1AudioProcessor& p, int bus, std::function<void (int)> openPage)
{
    std::array<RackUnit::Spec, 5> specs;
    const auto busName = ParamIDs::insertBusNames[bus + 1];
    const auto series = "PR7-K SERIES  BUS " + busName;
    const auto id = [bus] (const char* name) { return busId (bus, name); };

    // DRIVE (PR7-G's seven pedals): DRIVE in big digits, the model's own settings beside it, the bus's level on the ladder.
    {
        using Model = effects::Drive::Model;
        auto& s = specs[0];
        s.number = 2;
        s.name = "DRIVE";
        s.kind = "OVERDRIVE / DISTORTION / FUZZ  7 MODELS";
        s.series = series;
        s.onParameterIds = { id ("driveOn") };
        s.powerTooltip = "DRIVE on or off, on bus " + busName + ". Click POWER (the word) or EDIT for its page";
        const auto modelId = id ("driveModel");
        const auto modelKey = [&p, modelId] (Model model, const char* tip)
        {
            return RackUnit::Key { effects::Drive::modelNames[(int) model].toUpperCase(), tip,
                                   [&p, modelId, model] { return juce::roundToInt (valueOf (p, modelId)) == (int) model; },
                                   [&p, modelId, model] { setValue (p, modelId, (float) (int) model); } };
        };
        s.keys[0] = modelKey (Model::screamer, "BANSHEE: a TS808-style overdrive, mids pushed, bass clean");
        s.keys[1] = modelKey (Model::rabid, "RABID: a RAT-style distortion");
        s.keys[2] = modelKey (Model::muff, "COSMONAUT: a green Russian Big Muff-style fuzz (the other models on the page)");
        s.knobs = { RackUnit::Knob { id ("driveGain"), "DRIVE" }, RackUnit::Knob { id ("driveLevel"), "LEVEL" } };
        s.ladderTitle = "BUS";
        s.ladderMarks = { -3.0f, -9.0f, -18.0f, -30.0f, -48.0f };
        s.ladderLabels = { "-3", "-9", "-18", "-30", "-48" };
        s.ladderReading = [&p, bus] { return p.getInsertPeakDb (bus); };
        s.paintReadout = [&p, bus, id] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto settings = p.getInsertDriveSettings (bus);
            const auto h = left.getHeight() * 0.56f;
            drawNumber (g, juce::String (settings.drive, 1), left.getTopLeft(), h);
            line (g, "DRIVE", left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            juce::StringArray rows { textOf (p, id ("driveModel")).toUpperCase() };
            if (settings.model == Model::abyss)
                rows.add ("HIGH " + textOf (p, id ("driveHigh")) + "  LOW " + textOf (p, id ("driveLow")));
            else if (settings.model != Model::halo)
                rows.add ("TONE " + textOf (p, id ("driveTone")));
            if (settings.model == Model::skyline)
                rows.add ("ATTACK " + textOf (p, id ("driveAttack")) + "  GATE " + textOf (p, id ("driveGate")));
            rows.add ("LEVEL " + textOf (p, id ("driveLevel")));
            column (g, content, rows, content.getHeight() * 0.16f);
        };
        s.footTitle = "MODEL";
        s.footText = [&p, modelId] { return textOf (p, modelId); };
        s.onEdit = [openPage] { openPage (0); };
    }

    // GLITCH (PR7-G's): LENGTH in big digits (ms, or the note at the song's tempo), the mode and its settings.
    {
        using Mode = effects::Glitch::Mode;
        auto& s = specs[1];
        s.number = 3;
        s.name = "GLITCH";
        s.kind = "GLITCH / STUTTER  5 MODES";
        s.series = series;
        s.onParameterIds = { id ("glitchOn") };
        s.powerTooltip = "GLITCH on or off, on bus " + busName + ". Click POWER (the word) or EDIT for its page";
        const auto modeId = id ("glitchMode");
        const auto modeKey = [&p, modeId] (Mode mode, const char* tip)
        {
            return RackUnit::Key { effects::Glitch::modeNames[(int) mode].toUpperCase(), tip,
                                   [&p, modeId, mode] { return juce::roundToInt (valueOf (p, modeId)) == (int) mode; },
                                   [&p, modeId, mode] { setValue (p, modeId, (float) (int) mode); } };
        };
        s.keys[0] = modeKey (Mode::sequence, "Tempo-locked stutters: a slice repeated instead, like a beat-repeat edit");
        s.keys[1] = modeKey (Mode::interfere, "A failing signal: pieces dropped, reversed or caught in a buzzing loop");
        s.keys[2] = modeKey (Mode::killswitch, "A toggle switch flicked in time: the end of each step cut");
        s.knobs = { RackUnit::Knob { id ("glitchDensity"), "DENSITY" }, RackUnit::Knob { id ("glitchMix"), "MIX" } };
        s.ladderTitle = "BUS";
        s.ladderMarks = { -3.0f, -9.0f, -18.0f, -30.0f, -48.0f };
        s.ladderLabels = { "-3", "-9", "-18", "-30", "-48" };
        s.ladderReading = [&p, bus] { return p.getInsertPeakDb (bus); };
        s.paintReadout = [&p, bus, id] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto settings = p.getInsertGlitchSettings (bus);
            const auto bpm = juce::jmax (1.0, p.getHostBpm());
            const auto ms = settings.sync ? effects::Glitch::syncBeats[settings.division] * 60000.0 / bpm : (double) settings.lengthMs;
            const auto h = left.getHeight() * 0.56f;
            const auto end = drawNumber (g, juce::String (juce::roundToInt (ms)), left.getTopLeft(), h);
            line (g, "ms", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            line (g, settings.sync ? textOf (p, id ("glitchDivision")) + " AT " + juce::String (bpm, 0) + " BPM" : juce::String ("FREE"),
                  left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            column (g, content, { textOf (p, id ("glitchMode")).toUpperCase(), "DENSITY " + textOf (p, id ("glitchDensity")),
                                  "PITCH " + textOf (p, id ("glitchPitch")).toUpperCase(), "CHAOS " + textOf (p, id ("glitchChaos")) },
                    content.getHeight() * 0.16f);
        };
        s.footTitle = "MODE";
        s.footText = [&p, modeId] { return textOf (p, modeId); };
        s.onEdit = [openPage] { openPage (1); };
    }

    specs[2] = makeModSpec (p, ParamIDs::insModIds (bus), 4, "MOD", series, "MOD on or off, on bus " + busName + ". Click POWER (the word) or EDIT for its page",
                            [&p, bus] { return p.getInsertModSettings (bus); }, [&p, bus] { return p.getInsertModSweepPhase (bus); },
                            [openPage] { openPage (2); });
    specs[3] = makeLoFiSpec (p, id, 5, series, [&p, bus] { return p.getInsertLoFiSettings (bus); }, "BUS",
                             [&p, bus] { return p.getInsertPeakDb (bus); }, [openPage] { openPage (3); });
    specs[3].powerTooltip = "LO-FI on or off, on bus " + busName + ". Click POWER (the word) or EDIT for its page";

    // THE WAH (0.51.0): first on the bus (drawn at the top, numbered 1; last in this list so the others keep their
    // places). Where the filter is now in big digits (Hz), the mode and its settings beside it; the ladder is the pedal.
    {
        using Mode = effects::Wah::Mode;
        auto& s = specs[4];
        s.number = 1;
        s.name = "WAH";
        s.kind = "WAH / AUTO-WAH  3 MODES";
        s.series = series;
        s.onParameterIds = { id ("wahOn") };
        s.powerTooltip = "WAH on or off, on bus " + busName + " (before the DRIVE). Click POWER (the word) or EDIT for its page";
        const auto modeId = id ("wahMode");
        const auto modeKey = [&p, modeId] (Mode mode, const char* tip)
        {
            return RackUnit::Key { effects::Wah::modeNames[(int) mode].toUpperCase(), tip,
                                   [&p, modeId, mode] { return juce::roundToInt (valueOf (p, modeId)) == (int) mode; },
                                   [&p, modeId, mode] { setValue (p, modeId, (float) (int) mode); } };
        };
        s.keys[0] = modeKey (Mode::pedal, "PEDAL: the PEDAL knob rocks it, heel to toe. Route EXPRESSION to it (the EXPR wheel or your pedal) in the MOD matrix");
        s.keys[1] = modeKey (Mode::autoWah, "AUTO: it opens with how loud you play, up from the PEDAL by DEPTH");
        s.keys[2] = modeKey (Mode::lfo, "LFO: it sweeps by itself, free or in time with the song, up from the PEDAL by DEPTH");
        s.knobs = { RackUnit::Knob { id ("wahPosition"), "PEDAL" }, RackUnit::Knob { id ("wahResonance"), "RESONANCE" } };
        s.ladderTitle = "PEDAL";
        s.ladderMarks = { 0.9f, 0.7f, 0.5f, 0.3f, 0.1f };
        s.ladderLabels = { "TOE", "", "", "", "HEEL" };
        s.ladderReading = [&p, bus] { return p.getInsertWahSettings (bus).on ? p.getInsertWahSweep (bus) : -1.0f; };
        s.paintReadout = [&p, bus, id] (juce::Graphics& g, juce::Rectangle<float> glass)
        {
            auto content = glass.reduced (glass.getWidth() * 0.045f, glass.getHeight() * 0.14f);
            auto left = content.removeFromLeft (content.getWidth() * 0.5f);
            const auto settings = p.getInsertWahSettings (bus);
            const auto sweep = settings.on ? p.getInsertWahSweep (bus) : settings.position;
            const auto hz = effects::Wah::frequencyFor (settings.range, sweep);
            const auto h = left.getHeight() * 0.56f;
            const auto end = drawNumber (g, hz >= 1000.0f ? juce::String (hz / 1000.0f, 2) : juce::String (juce::roundToInt (hz)), left.getTopLeft(), h);
            line (g, hz >= 1000.0f ? "kHz" : "Hz", { end + 6.0f, left.getY(), left.getRight() - end, h * 0.5f }, h * 0.24f);
            line (g, "PEDAL " + juce::String (juce::roundToInt (sweep * 100.0f)) + "%", left.withTop (left.getY() + h * 1.1f).withHeight (h * 0.4f), h * 0.22f);
            juce::StringArray rows { textOf (p, id ("wahMode")).toUpperCase() + "  " + textOf (p, id ("wahRange")).toUpperCase(),
                                     "RESONANCE " + textOf (p, id ("wahResonance")) };
            if (settings.mode == Mode::autoWah)
                rows.add ("SENS " + textOf (p, id ("wahSensitivity")) + "  DEPTH " + textOf (p, id ("wahDepth")));
            else if (settings.mode == Mode::lfo)
                rows.add ((settings.sync > 0 ? textOf (p, id ("wahSync")) : textOf (p, id ("wahRate"))) + "  DEPTH " + textOf (p, id ("wahDepth")));
            rows.add ("MIX " + textOf (p, id ("wahMix")) + "  " + textOf (p, id ("wahLevel")));
            column (g, content, rows, content.getHeight() * 0.16f);
        };
        s.footTitle = "RANGE";
        s.footText = [&p, rangeId = id ("wahRange")] { return textOf (p, rangeId); };
        s.onEdit = [openPage] { openPage (4); };
    }
    return specs;
}
