#pragma once

#include "PluginProcessor.h"
#include "ui/SynthControls.h"

// WAR DRUMS' page (1.71.0): the circle seen from above, six drums round a fire, each glowing as it's struck; the
// pattern below as six lanes of 16 steps (the steps AMOUNT hasn't brought in dim, the step playing outlined); across the
// top how near the circle is and how many strikes; under it ON, AMOUNT, PATTERN, TONE, SPACE, WIDTH and LEVEL.
class WarDrumsDisplay final : public juce::Component,
                              public juce::SettableTooltipClient,
                              private juce::Timer
{
public:
    explicit WarDrumsDisplay (ParagonX1AudioProcessor&);
    void paint (juce::Graphics&) override;

private:
    void timerCallback() override { repaint(); }
    ParagonX1AudioProcessor& processor;
};

class WarDrumsPage final : public juce::Component
{
public:
    explicit WarDrumsPage (ParagonX1AudioProcessor&);
    std::function<void()> onClose;

    void paint (juce::Graphics&) override;
    void resized() override;
    WarDrumsDisplay& getDisplay() noexcept { return display; }
    std::vector<ParamControl*> getShownControls();

private:
    WarDrumsDisplay display;
    std::vector<std::unique_ptr<ParamControl>> top, controls;
    juce::TextButton back { "BACK TO RACK" };
};
