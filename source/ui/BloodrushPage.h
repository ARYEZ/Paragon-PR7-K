#pragma once

#include "PluginProcessor.h"
#include "ui/SynthControls.h"

// BLOODRUSH's page (1.56.0): the club's floor: two cycles of 16 steps as a row of lights, the pattern's strikes raised
// (the first tier tallest), the swung ones set late, lit as AMOUNT brings their tier in, the step struck now flashing;
// over them the black sun, its corona flaring with every strike; across the top the pattern, STEP, SWING, ACCENT and
// LIFT; under it ON, AMOUNT, PATTERN, STEP, SWING, ACCENT and LIFT.
class BloodrushDisplay final : public juce::Component,
                            public juce::SettableTooltipClient,
                            private juce::Timer
{
public:
    explicit BloodrushDisplay (ParagonX1AudioProcessor&);
    void paint (juce::Graphics&) override;
    float getFlash() const noexcept { return flash; }

private:
    void timerCallback() override;
    ParagonX1AudioProcessor& processor;
    int shownStrikes = 0;
    float flash = 0.0f;   // 1 on a strike, fading
};

class BloodrushPage final : public juce::Component
{
public:
    explicit BloodrushPage (ParagonX1AudioProcessor&);
    std::function<void()> onClose;

    void paint (juce::Graphics&) override;
    void resized() override;
    BloodrushDisplay& getDisplay() noexcept { return display; }
    std::vector<ParamControl*> getShownControls();

private:
    BloodrushDisplay display;
    std::vector<std::unique_ptr<ParamControl>> top, controls;
    juce::TextButton back { "BACK TO RACK" };
};
