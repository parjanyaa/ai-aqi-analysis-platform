from aqi_platform.models import Location


def test_location_label_removes_duplicates():
    location = Location(name="Pune", latitude=18.52, longitude=73.86, admin1="Maharashtra", country="India")
    assert location.label == "Pune, Maharashtra, India"
