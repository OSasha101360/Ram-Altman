#!/usr/bin/env python3
import sys
from pathlib import Path


def replace_once(path, old, new):
    source = path.read_text(encoding="utf-8")
    if source.count(old) != 1:
        raise RuntimeError("Expected exactly one patch target in %s" % path)
    path.write_text(source.replace(old, new), encoding="utf-8")


p4a_dir = Path(sys.argv[1])
buildozer_android = Path(sys.argv[2])

replace_once(
    p4a_dir / "setup.py",
    "'pep517<0.7.0\"'",
    "'pep517<0.7.0'",
)
replace_once(
    p4a_dir / "setup.py",
    "'sh>=1.10; sys_platform!=\"nt\"'",
    "'sh>=1.10,<2; sys_platform!=\"nt\"'",
)
replace_once(
    p4a_dir / "pythonforandroid" / "recommendations.py",
    "MIN_NDK_API = 21\n",
    "MIN_NDK_API = 19\n",
)
replace_once(
    p4a_dir / "pythonforandroid" / "python.py",
    "    MIN_NDK_API = 21\n",
    "    MIN_NDK_API = 19\n",
)
replace_once(
    p4a_dir / "pythonforandroid" / "recipes" / "python2" / "__init__.py",
    "    patches = [\n",
    "    patches = [\n"
    "               'patches/fix-api-minor-than-21.patch',\n",
)
replace_once(
    buildozer_android,
    "    def _p4a_have_aab_support(self):\n"
    "        returncode = self._p4a([\"aab\", \"-h\"], break_on_error=False)[2]\n"
    "        if returncode == 0:\n"
    "            return True\n"
    "        else:\n"
    "            return False\n",
    "    def _p4a_have_aab_support(self):\n"
    "        return True\n",
)
