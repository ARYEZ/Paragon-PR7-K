#pragma once

#include "PluginProcessor.h"
#include "ui/SynthControls.h"

// DUST's page (1.63.0): a field of points of light, one for each of a hundred notes; the share AMOUNT chooses (half at
// full) drifts off to the right as grey ash, breaking into GRAIN-sized flecks, while notes crumble now; across the top
// the share, WHEN and CRUMBLE, and the notes chosen, crumbling and gone; under it ON, AMOUNT, WHEN, CRUMBLE, GRAIN and
// ASH.
class DustDisplay final : public juce::Component,
                          public juce::SettableTooltipClient,
                          private juce::Timer
{
public:
    explicit DustDisplay (ParagonX1AudioProcessor&);
    void paint (juce::Graphics&) override;
    float getDrift() const noexcept { return drift; }

private:
    void timerCallback() override;
    ParagonX1AudioProcessor& processor;
    float drift = 0.0f;   // the ash's movement, faster while notes crumble
};

class DustPage final : public juce::Component
{
public:
    explicit DustPage (ParagonX1AudioProcessor&);
    std::function<void()> onClose;

    void paint (juce::Graphics&) override;
    void resized() override;
    DustDisplay& getDisplay() noexcept { return display; }
    std::vector<ParamControl*> getShownControls();

private:
    DustDisplay display;
    std::vector<std::unique_ptr<ParamControl>> top, controls;
    juce::TextButton back { "BACK TO RACK" };
};
