#include "ElevatedStart.h"

#ifdef _WIN32
 #ifndef NOMINMAX
  #define NOMINMAX
 #endif
 #ifndef WIN32_LEAN_AND_MEAN
  #define WIN32_LEAN_AND_MEAN
 #endif
 #include <windows.h>
 #include <shellapi.h>

namespace
{
    std::wstring wide (const std::string& utf8)
    {
        if (utf8.empty())
            return {};
        const int n = MultiByteToWideChar (CP_UTF8, 0, utf8.data(), (int) utf8.size(), nullptr, 0);
        std::wstring w ((size_t) n, L'\0');
        MultiByteToWideChar (CP_UTF8, 0, utf8.data(), (int) utf8.size(), w.data(), n);
        return w;
    }
}

std::string elevated::start (const std::string& programUtf8, const std::string& argumentsUtf8)
{
    const auto program = wide (programUtf8);
    const auto arguments = wide (argumentsUtf8);
    SHELLEXECUTEINFOW info {};
    info.cbSize = sizeof (info);
    info.fMask = SEE_MASK_NOASYNC;   // (returns once the program has started, or the prompt was refused)
    info.lpVerb = L"runas";
    info.lpFile = program.c_str();
    info.lpParameters = arguments.c_str();
    info.nShow = SW_SHOWNORMAL;
    if (ShellExecuteExW (&info))
        return {};
    const auto code = GetLastError();
    if (code == ERROR_CANCELLED)
        return "declined";
    return "Windows error " + std::to_string ((unsigned long) code);
}
#else
std::string elevated::start (const std::string&, const std::string&)
{
    return "only on Windows";
}
#endif
