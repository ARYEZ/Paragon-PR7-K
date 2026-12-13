#pragma once

#include "PluginProcessor.h"
#include "ui/SynthControls.h"

// ZERO G's page (1.74.0): the cycle as a track of bars, the part that floats lifted off it and the place now lit; a
// figure on it rising as the weight goes and dropping back on the landing, the shimmer glowing round it and the floor
// flashing with the boom; across the top the weight lost, the semitones risen and the landings so far; under it ON,
// AMOUNT, CYCLE, RISE, AIR, DROP and WIDTH.
class ZeroGDisplay final : public juce::Component,
                           public juce::SettableTooltipClient,
                           private juce::Timer
{
public:
    explicit ZeroGDisplay (ParagonX1AudioProcessor&);
    void paint (juce::Graphics&) override;

private:
    void timerCallback() override { repaint(); }
    ParagonX1AudioProcessor& processor;
};

class ZeroGPage final : public juce::Component
{
public:
    explicit ZeroGPage (ParagonX1AudioProcessor&);
    std::function<void()> onClose;

    void paint (juce::Graphics&) override;
    void resized() override;
    ZeroGDisplay& getDisplay() noexcept { return display; }
    std::vector<ParamControl*> getShownControls();

private:
    ZeroGDisplay display;
    std::vector<std::unique_ptr<ParamControl>> top, controls;
    juce::TextButton back { "BACK TO RACK" };
};
