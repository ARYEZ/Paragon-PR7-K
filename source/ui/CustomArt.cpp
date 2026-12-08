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
    }

    juce::File folder()
    {
        if (overrideFolder() != juce::File())
            return overrideFolder();
        return RigLibrary::defaultFolder().getChildFile ("Artwork");
    }

    void setFolderForTest (const juce::File& f)
    {
        overrideFolder() = f;
        cache().clear();
        ++counter();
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
            error = "The Artwork folder couldn't be made (" + folder().getFullPathName() + ").";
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
        ++counter();
        Finish::changes().sendSynchronousChangeMessage();
        return true;
    }

    void remove (int bank, bool wide)
    {
        if (! validBank (bank))
            return;
        auto removed = false;
        for (auto* ext : extensions)
        {
            const auto f = folder().getChildFile (stemFor (bank, wide) + ext);
            if (f.existsAsFile())
            {
                cache().erase (f.getFullPathName());
                removed = f.deleteFile() || removed;
            }
        }
        if (removed)
        {
            ++counter();
            Finish::changes().sendSynchronousChangeMessage();
        }
    }

    int version() { return counter(); }
}
