#include "CustomArt.h"
#include "Finish.h"
#include "../rigs/Rig.h"
#include "../rigs/RigLibrary.h"

#include <map>

namespace customart
{
    namespace
    {
        juce::File& overrideFolder()
        {
            static juce::File f;
            return f;
        }
        int& counter()
        {
            static int v = 0;
            return v;
        }
        const char* const extensions[] { ".png", ".jpg", ".jpeg" };

        struct Cached { juce::Time modified; juce::int64 size = 0; juce::Image image; };
        std::map<juce::String, Cached>& cache()
        {
            static std::map<juce::String, Cached> c;
            return c;
        }
        bool validBank (int bank) { return bank >= 0 && bank < Rig::numBanksWithExpansions(); }

        constexpr auto folderKey = "customArtFolder";
        struct Chosen { bool read = false; juce::File folder; };
        Chosen& chosen()
        {
            static Chosen c;
            if (! c.read)
            {
                c.read = true;
                const auto path = Finish::getSetting (folderKey);
                if (juce::File::isAbsolutePath (path))
                    c.folder = juce::File (path);
            }
            return c;
        }

        bool isPicture (const juce::File& f)
        {
            const auto ext = f.getFileExtension().toLowerCase();
            for (auto* e : extensions)
                if (ext == e)
                    return true;
            return false;
        }

        // "SLINGBLADE_Faceplate" and "slingblade  faceplate" both read "slingblade faceplate".
        juce::String normalised (juce::String name)
        {
            name = name.toLowerCase().replaceCharacters ("_-", "  ").trim();
            while (name.contains ("  "))
                name = name.replace ("  ", " ");
            return name;
        }

        // The pictures in the folder: what rescan compares.
        juce::String signature()
        {
            juce::String s (folder().getFullPathName());
            for (const auto& f : folder().findChildFiles (juce::File::findFiles, false, "*"))
                if (isPicture (f))
                    s << "|" << f.getFileName() << ":" << f.getLastModificationTime().toMilliseconds() << ":" << f.getSize();
            return s;
        }
        juce::String& lastSignature()
        {
            static juce::String s;
            return s;
        }

        void changed()
        {
            ++counter();
            lastSignature() = signature();
            Finish::changes().sendSynchronousChangeMessage();
        }
    }

    juce::File folder()
    {
        if (chosen().folder != juce::File() && chosen().folder.isDirectory())
            return chosen().folder;
        if (overrideFolder() != juce::File())
            return overrideFolder();   // tests: in place of the presets folder's Artwork
        return RigLibrary::defaultFolder().getChildFile ("Artwork");
    }

    void setFolderForTest (const juce::File& f)
    {
        overrideFolder() = f;
        chosen().read = true;
        chosen().folder = juce::File();
        cache().clear();
        ++counter();
        lastSignature() = signature();
    }

    juce::File chosenFolder() { return chosen().folder; }

    void setChosenFolder (const juce::File& f)
    {
        chosen().folder = f;
        if (overrideFolder() == juce::File())   // (tests don't touch this computer's settings)
            Finish::setSetting (folderKey, f == juce::File() ? juce::String() : f.getFullPathName());
        cache().clear();
        changed();
    }

    bool chosenFolderMissing() { return chosen().folder != juce::File() && ! chosen().folder.isDirectory(); }

    bool rescan()
    {
        const auto now = signature();
        if (now == lastSignature())
            return false;
        changed();
        return true;
    }

    juce::String stemFor (int bank, bool wide)
    {
        return Rig::bankName (bank) + (wide ? " faceplate" : " tall");
    }

    juce::File fileFor (int bank, bool wide)
    {
        if (! validBank (bank))
            return {};
        for (auto* ext : extensions)
        {
            const auto f = folder().getChildFile (stemFor (bank, wide) + ext);
            if (f.existsAsFile())
                return f;
        }
        // Not under its exact name: the same name in another case or with "_" / "-" for spaces.
        const auto wanted = normalised (stemFor (bank, wide));
        auto files = folder().findChildFiles (juce::File::findFiles, false, "*");
        files.sort();
        for (const auto& f : files)
            if (isPicture (f) && normalised (f.getFileNameWithoutExtension()) == wanted)
                return f;
        return {};
    }

    juce::Image load (int bank, bool wide)
    {
        const auto file = fileFor (bank, wide);
        if (file == juce::File())
            return {};
        auto& c = cache()[file.getFullPathName()];
        if (c.image.isValid() && c.modified == file.getLastModificationTime() && c.size == file.getSize())
            return c.image;
        auto image = juce::ImageFileFormat::loadFrom (file);
        if (image.isValid())
        {
            // A huge photo would cost hundreds of MB once decoded: kept no bigger than the faceplate drawn at 4/3x.
            const auto scale = juce::jmin (1.0, 2840.0 / image.getWidth(), 1680.0 / image.getHeight());
            if (scale < 1.0)
                image = image.rescaled (juce::jmax (1, juce::roundToInt (image.getWidth() * scale)),
                                        juce::jmax (1, juce::roundToInt (image.getHeight() * scale)),
                                        juce::Graphics::highResamplingQuality);
            image = image.convertedToFormat (juce::Image::RGB);
        }
        c = { file.getLastModificationTime(), file.getSize(), image };
        return image;
    }

    bool install (int bank, bool wide, const juce::File& source, juce::String& error)
    {
        if (! validBank (bank))
        {
            error = "No bank is chosen.";
            return false;
        }
        if (! juce::ImageFileFormat::loadFrom (source).isValid())
        {
            error = "\"" + source.getFileName() + "\" couldn't be read as a picture (JPEG or PNG).";
            return false;
        }
        auto ext = source.getFileExtension().toLowerCase();
        if (ext != ".png" && ext != ".jpg" && ext != ".jpeg")
            ext = ".png";   // (another format JUCE reads, e.g. GIF: kept under a name PR7-K looks for)
        if (! folder().createDirectory())
        {
            error = "The pictures' folder couldn't be made (" + folder().getFullPathName() + ").";
            return false;
        }
        const auto target = folder().getChildFile (stemFor (bank, wide) + ext);
        if (source != target)
        {
            remove (bank, wide);
            if (ext == ".png" && source.getFileExtension().toLowerCase() != ".png")
            {
                // Saved again as PNG so its name says what it is.
                juce::PNGImageFormat png;
                juce::FileOutputStream out (target);
                if (! out.openedOk() || ! png.writeImageToStream (juce::ImageFileFormat::loadFrom (source), out))
                {
                    error = "Couldn't write " + target.getFullPathName() + ".";
                    return false;
                }
            }
            else if (! source.copyFileTo (target))
            {
                error = "Couldn't copy the picture to " + target.getFullPathName() + ".";
                return false;
            }
        }
        cache().erase (target.getFullPathName());
        changed();
        return true;
    }

    void remove (int bank, bool wide)
    {
        if (! validBank (bank))
            return;
        auto removed = false;
        for (auto f = fileFor (bank, wide); f != juce::File(); f = fileFor (bank, wide))
        {
            cache().erase (f.getFullPathName());
            if (! f.deleteFile())
                break;
            removed = true;
        }
        if (removed)
            changed();
    }

    int version() { return counter(); }
}
