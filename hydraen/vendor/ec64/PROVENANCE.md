# Echo 64 reference codec provenance

The files ec64.py, test_ec64.py and LICENSE are unmodified UTF-8 copies
from the public MIT-licensed Keywebco/echo-64 repository pinned to
a6e9ff65e17e5308d43fca48083c39d890b9b192.
Source: https://github.com/Keywebco/echo-64/tree/a6e9ff65e17e5308d43fca48083c39d890b9b192

The codec is standard-library-only. The upstream pytest suite requires
pytest; that package was not available in the build environment.
The upstream built-in 12 golden vectors and the Hydraen stdlib tests
were run instead. Preserve the license and pin when reusing these files.
This codec is encoding, not encryption or authentication.
