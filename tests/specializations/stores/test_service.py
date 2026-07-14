#
# Blue Brain Nexus Forge is free software: you can redistribute it and/or modify
# it under the terms of the GNU Lesser General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# Blue Brain Nexus Forge is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU Lesser
# General Public License for more details.
#
# You should have received a copy of the GNU Lesser General Public License
# along with Blue Brain Nexus Forge. If not, see <https://choosealicense.com/licenses/lgpl-3.0/>.

from kgforge.specializations.stores.nexus.service import Service

UMBRELLA = Service.METADATA_UMBRELLA_FIELD
METADATA_TERMS = {"_project", "_rev", "_deprecated"}


def test_partition_lifts_only_known_umbrella_subkeys():
    payload = {
        "@id": "http://example.org/id",
        "@type": "Person",
        "name": "Jane",
        UMBRELLA: {"_project": "org/proj", "_rev": 3, "_unknown": "dropped"},
    }
    metadata, data = Service.partition_metadata_and_data(payload, METADATA_TERMS, UMBRELLA)
    # only the umbrella subkeys present in the metadata context are kept, the unknown one is discarded
    assert metadata == {"_project": "org/proj", "_rev": 3}
    # the umbrella field itself never leaks into the data
    assert data == {"@id": "http://example.org/id", "@type": "Person", "name": "Jane"}


def test_partition_splits_root_level_fields():
    payload = {"name": "Jane", "_project": "org/proj", "_rev": 3, "extra": 1}
    metadata, data = Service.partition_metadata_and_data(payload, METADATA_TERMS, UMBRELLA)
    assert metadata == {"_project": "org/proj", "_rev": 3}
    assert data == {"name": "Jane", "extra": 1}


def test_partition_merges_root_and_umbrella_metadata():
    payload = {"name": "Jane", "_project": "org/proj", UMBRELLA: {"_rev": 3, "_unknown": "dropped"}}
    metadata, data = Service.partition_metadata_and_data(payload, METADATA_TERMS, UMBRELLA)
    assert metadata == {"_project": "org/proj", "_rev": 3}
    assert data == {"name": "Jane"}


def test_partition_leaves_non_dict_umbrella_in_data():
    payload = {"name": "Jane", UMBRELLA: "not-a-dict"}
    metadata, data = Service.partition_metadata_and_data(payload, METADATA_TERMS, UMBRELLA)
    assert metadata == {}
    assert data == {"name": "Jane", UMBRELLA: "not-a-dict"}
