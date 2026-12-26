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
    p4a_dir
    / "pythonforandroid"
    / "recipes"
    / "python2"
    / "patches"
    / "fix-api-minor-than-21.patch",
    "@@ -215,7 +215,11 @@ PyLocale_localeconv(PyObject* self)\n"
    "         return NULL;\n\n"
    "     /* if LC_NUMERIC is different in the C library, use saved value */\n"
    "+#if defined(__ANDROID_API__) && __ANDROID_API__ >= 21\n"
    "     l = localeconv();\n"
    "+#else\n"
    "+    decimal_point = \".\";\n"
    "+#endif\n\n"
    "     /* hopefully, the localeconv result survives the C library calls\n"
    "        involved herein */\n",
    "",
)
replace_once(
    p4a_dir
    / "pythonforandroid"
    / "recipes"
    / "python2"
    / "patches"
    / "fix-api-minor-than-21.patch",
    " Py_LOCAL_INLINE(void)\n"
    " change_decimal_from_locale_to_dot(char* buffer)\n"
    " {\n"
    "+#if defined(__ANDROID_API__) && __ANDROID_API__ >= 21\n"
    "+/* NDK version for SDK below 21 doesn't implement the whole C++11 standard in\n"
    "+   the STL. locale.h header has stubs for localeconv() method, but the library\n"
    "+   doesn't implement it. The closest Android SDK that implement localeconv()\n"
    "+   is SDK 21*/\n"
    "     struct lconv *locale_data = localeconv();\n"
    "     const char *decimal_point = locale_data->decimal_point;\n"
    "+#else\n"
    "+    decimal_point = \".\";\n"
    "+#endif\n",
    " Py_LOCAL_INLINE(void)\n"
    " change_decimal_from_locale_to_dot(char* buffer)\n"
    " {\n"
    "+    const char *decimal_point;\n"
    "+#if defined(__ANDROID_API__) && __ANDROID_API__ >= 21\n"
    "+/* NDK version for SDK below 21 doesn't implement the whole C++11 standard in\n"
    "+   the STL. locale.h header has stubs for localeconv() method, but the library\n"
    "+   doesn't implement it. The closest Android SDK that implement localeconv()\n"
    "+   is SDK 21*/\n"
    "     struct lconv *locale_data = localeconv();\n"
    "-    const char *decimal_point = locale_data->decimal_point;\n"
    "+    decimal_point = locale_data->decimal_point;\n"
    "+#else\n"
    "+    decimal_point = \".\";\n"
    "+#endif\n",
)
replace_once(
    p4a_dir
    / "pythonforandroid"
    / "recipes"
    / "python2"
    / "patches"
    / "fix-api-minor-than-21.patch",
    "@@ -375,8 +389,16 @@ PyOS_string_to_double(const char *s,\n",
    "@@ -375,8 +389,17 @@ PyOS_string_to_double(const char *s,\n",
)
replace_once(
    p4a_dir / "pythonforandroid" / "recipes" / "python2" / "__init__.py",
    "    patches = [\n",
    "    patches = [\n"
    "               'patches/fix-api-minor-than-21.patch',\n",
)
replace_once(
    p4a_dir / "pythonforandroid" / "graph.py",
    "from copy import deepcopy\n",
    "",
)
replace_once(
    p4a_dir / "pythonforandroid" / "graph.py",
    "\n\ndef get_dependency_tuple_list_for_recipe(recipe, blacklist=None):",
    "\n\ndef clone_order(order):\n"
    "    new_order = RecipeOrder(order.ctx)\n"
    "    new_order.update(order)\n"
    "    return new_order\n"
    "\n\ndef get_dependency_tuple_list_for_recipe(recipe, blacklist=None):",
)
replace_once(
    p4a_dir / "pythonforandroid" / "graph.py",
    "new_orders.append(deepcopy(order))",
    "new_orders.append(clone_order(order))",
)
replace_once(
    p4a_dir / "pythonforandroid" / "graph.py",
    "new_order = deepcopy(order)",
    "new_order = clone_order(order)",
)
replace_once(
    p4a_dir / "pythonforandroid" / "util.py",
    "virtualenv = sh.which('virtualenv2')",
    "virtualenv = sh.which('virtualenv2').stdout.decode('utf-8').strip()",
)
replace_once(
    p4a_dir / "pythonforandroid" / "build.py",
    'self.ccache = sh.which("ccache")',
    'self.ccache = sh.which("ccache").stdout.decode("utf-8").strip()',
)
replace_once(
    p4a_dir / "pythonforandroid" / "build.py",
    "readelf = sh.which('readelf').strip()",
    "readelf = sh.which('readelf').stdout.decode('utf-8').strip()",
)
replace_once(
    p4a_dir / "pythonforandroid" / "recipe.py",
    "        python_command = sh.Command(\"python{}\".format(\n"
    "            self.ctx.python_recipe.major_minor_version_string.split(\".\")[0]\n"
    "        ))\n",
    "        python_command = sh.Command(\"python3\")\n",
)
replace_once(
    buildozer_android,
    "        expected_dist_dir = join(self._build_dir, 'dists', dist_name)\n"
    "        if exists(expected_dist_dir):\n"
    "            return expected_dist_dir\n\n"
    "        # If no directory has been found yet, our dist probably\n"
    "        # doesn't exist yet, so use the expected name\n"
    "        return expected_dist_dir\n",
    "        expected_dist_dir = join(self._build_dir, 'dists', dist_name)\n"
    "        if exists(expected_dist_dir):\n"
    "            return expected_dist_dir\n\n"
    "        for arch in self._archs:\n"
    "            arch_dist_dir = join(\n"
    "                self._build_dir, 'dists', '{}__{}'.format(dist_name, arch))\n"
    "            if exists(arch_dist_dir):\n"
    "                return arch_dist_dir\n\n"
    "        # If no directory has been found yet, our dist probably\n"
    "        # doesn't exist yet, so use the expected name\n"
    "        return expected_dist_dir\n",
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
