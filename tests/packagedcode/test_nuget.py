#
# Copyright (c) nexB Inc. and others. All rights reserved.
# ScanCode is a trademark of nexB Inc.
# SPDX-License-Identifier: Apache-2.0
# See http://www.apache.org/licenses/LICENSE-2.0 for the license text.
# See https://github.com/nexB/scancode-toolkit for support or download.
# See https://aboutcode.org for more information about nexB OSS projects.
#

import os

import pytest

from packagedcode import nuget
from packages_test_utils import PackageTester
from scancode_config import REGEN_TEST_FIXTURES


class TestNuget(PackageTester):
    test_data_dir = os.path.join(os.path.dirname(__file__), 'data')

    def test_nuspec_is_package_data_file(self):
        test_file = self.get_test_loc('nuget/bootstrap.nuspec')
        assert nuget.NugetNuspecHandler.is_datafile(test_file)

    def test_parse_creates_package_from_nuspec_bootstrap(self):
        test_file = self.get_test_loc('nuget/bootstrap.nuspec')
        package = nuget.NugetNuspecHandler.parse(test_file)
        expected_loc = self.get_test_loc('nuget/bootstrap.nuspec.json.expected')
        self.check_packages_data(package, expected_loc, regen=REGEN_TEST_FIXTURES)

    def test_parse_creates_package_from_nuspec_entity_framework(self):
        test_file = self.get_test_loc('nuget/EntityFramework.nuspec')
        package = nuget.NugetNuspecHandler.parse(test_file)
        expected_loc = self.get_test_loc('nuget/EntityFramework.nuspec.json.expected')
        self.check_packages_data(package, expected_loc, regen=REGEN_TEST_FIXTURES)

    def test_parse_creates_package_from_nuspec_jquery_ui(self):
        test_file = self.get_test_loc('nuget/jQuery.UI.Combined.nuspec')
        package = nuget.NugetNuspecHandler.parse(test_file)
        expected_loc = self.get_test_loc('nuget/jQuery.UI.Combined.nuspec.json.expected')
        self.check_packages_data(package, expected_loc, regen=REGEN_TEST_FIXTURES)

    def test_parse_creates_package_from_nuspec_microsoft_asp_mvc(self):
        test_file = self.get_test_loc('nuget/Microsoft.AspNet.Mvc.nuspec')
        package = nuget.NugetNuspecHandler.parse(test_file)
        expected_loc = self.get_test_loc('nuget/Microsoft.AspNet.Mvc.nuspec.json.expected')
        self.check_packages_data(package, expected_loc, regen=REGEN_TEST_FIXTURES)

    def test_parse_creates_package_from_nuspec(self):
        test_file = self.get_test_loc('nuget/Microsoft.Net.Http.nuspec')
        package = nuget.NugetNuspecHandler.parse(test_file)
        expected_loc = self.get_test_loc('nuget/Microsoft.Net.Http.nuspec.json.expected')
        self.check_packages_data(package, expected_loc, regen=REGEN_TEST_FIXTURES)

    def test_parse_as_package(self):
        test_file = self.get_test_loc('nuget/Castle.Core.nuspec')
        package = nuget.NugetNuspecHandler.parse(test_file)
        expected_loc = self.get_test_loc('nuget/Castle.Core.nuspec.json.expected')
        self.check_packages_data(package, expected_loc, regen=REGEN_TEST_FIXTURES)

    def test_parse_as_package_only(self):
        test_file = self.get_test_loc('nuget/Castle.Core.nuspec')
        package = nuget.NugetNuspecHandler.parse(location=test_file, package_only=True)
        expected_loc = self.get_test_loc('nuget/Castle.Core.nuspec-package-only.json.expected')
        self.check_packages_data(package, expected_loc, regen=REGEN_TEST_FIXTURES, package_only=True)
    
    def test_parse_nuget_package_lock_json(self):
        test_file = self.get_test_loc('nuget/packages.lock.json')
        package = nuget.NugetPackagesLockHandler.parse(location=test_file)
        expected_loc = self.get_test_loc('nuget/packages.lock.json.expected')
        self.check_packages_data(package, expected_loc, regen=REGEN_TEST_FIXTURES, package_only=True)
    
    def test_package_lock_json_is_package_data_file(self):
        test_file = self.get_test_loc('nuget/packages.lock.json')
        assert nuget.NugetPackagesLockHandler.is_datafile(test_file)


@pytest.mark.parametrize('fallback_group, expected_fallback', [
    ('<group><dependency id="Common" version="1.0" /></group>', [('pkg:nuget/Common', '1.0', {})]),
    ('<group />', []),
])
def test_parse_nuspec_with_fallback_dependency_group(tmp_path, fallback_group, expected_fallback):
    manifest = tmp_path / 'Example.nuspec'
    manifest.write_text(f"""
        <package>
          <metadata>
            <id>Example</id>
            <version>1.0.0</version>
            <authors>Example</authors>
            <description>Example package</description>
            <dependencies>
              {fallback_group}
              <group targetFramework="net8.0">
                <dependency id="Specific" version="2.0" />
              </group>
            </dependencies>
          </metadata>
        </package>
    """, encoding='utf-8')

    package, = nuget.NugetNuspecHandler.parse(manifest, package_only=True)
    dependencies = [(d.purl, d.extracted_requirement, d.extra_data) for d in package.dependencies]
    assert dependencies == expected_fallback + [
        ('pkg:nuget/Specific', '2.0', {'framework': 'net8.0'}),
    ]
