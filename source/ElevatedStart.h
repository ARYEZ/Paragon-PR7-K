#pragma once

#include <string>

// (1.39.0) Starts a program with administrator rights (Windows' "runas": the UAC prompt), for the updater when
// PR7-K sits in a folder only an administrator may change (C:\Program Files\Common Files\VST3). In a file of its
// own because <windows.h>'s macros (min, max, ...) mustn't meet JUCE's code. Paths and arguments are UTF-8.
namespace elevated
{
    // Empty when it started; "declined" when the person said no to the prompt; else why it couldn't.
    // Elsewhere than Windows: "only on Windows".
    std::string start (const std::string& programUtf8, const std::string& argumentsUtf8);
}
