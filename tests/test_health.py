from aqi_platform.health import us_aqi_category


def test_aqi_categories():
    assert us_aqi_category(50)[0] == "Good"
    assert us_aqi_category(51)[0] == "Moderate"
    assert us_aqi_category(151)[0] == "Unhealthy"
    assert us_aqi_category(301)[0] == "Hazardous"

