"""Purpose-bound recipient categories; institution verifies actual invoice/service."""
PROVIDERS_BY_PURPOSE = {
    "tuition assistance": {"school", "institutional_service"}, "tuition fees": {"school"},
    "medical/rehabilitation support": {"hospital", "school", "institutional_service"}, "medical or rehabilitation support": {"hospital", "school", "institutional_service"}, "medical aid": {"hospital", "school", "institutional_service"},
    "assistive devices": {"vendor", "school", "institutional_service"}, "assistive technology": {"vendor", "school", "institutional_service"}, "assistive_technology": {"vendor", "school", "institutional_service"},
    "accessible transportation": {"transport", "school", "institutional_service"}, "accessible transport": {"transport", "school", "institutional_service"},
    "accessible accommodation": {"hostel", "school", "institutional_service"}, "accommodation & hostel": {"hostel", "school", "institutional_service"},
    "specialized academic tools": {"vendor", "school", "institutional_service"}, "accessible learning materials": {"vendor", "school", "institutional_service"},
    "mobility support": {"vendor", "transport", "school", "institutional_service"},
}


def validate_provider(purpose, recipient_type):
    from fastapi import HTTPException
    allowed = PROVIDERS_BY_PURPOSE.get(purpose.strip().casefold())
    if allowed is not None and recipient_type not in allowed:
        raise HTTPException(422, "Recipient category does not match the approved support purpose. Use the appropriate institutional/provider recipient.")
