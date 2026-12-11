#pragma once

#include "PluginProcessor.h"
#include "ui/SynthControls.h"

// SIDEKICK's page (1.67.0): the pattern's 16 steps as a row of cells, each as high as its note sits in the line (the
// octave-up steps higher), accents bright, slides joined to the next, the steps AMOUNT hasn't brought in dim; the step
// playing outlined; across the top the steps in, the note playing and how many it has played; under it ON, AMOUNT,
// PATTERN, OCTAVE, WAVE, CUTOFF, RESONANCE, ENVELOPE, DECAY, ACCENT and LEVEL.
class SidekickDisplay final : public juce::Component,
                              public juce::SettableTooltipClient,
                              private juce::Timer
{
public:
    explicit SidekickDisplay (ParagonX1AudioProcessor&);
    void paint (juce::Graphics&) override;

private:
    void timerCallback() override { repaint(); }
    ParagonX1AudioProcessor& processor;
};

class SidekickPage final : public juce::Component
{
public:
    explicit SidekickPage (ParagonX1AudioProcessor&);
    std::function<void()> onClose;

    void paint (juce::Graphics&) override;
    void resized() override;
    SidekickDisplay& getDisplay() noexcept { return display; }
    std::vector<ParamControl*> getShownControls();

private:
    SidekickDisplay display;
    std::vector<std::unique_ptr<ParamControl>> top, controls;
    juce::TextButton back { "BACK TO RACK" };
};
