def filter_extracted_pdf_json(data):
    """
    Filters the JSON produced by PDF extraction to reduce payload size
    before sending it to an LLM.

    Rules:
    - Remove keys: bounding box, font, font size, text color (even nested)
    - Remove objects where type == "image"
    - Works recursively on dicts and lists
    """

    KEYS_TO_REMOVE = {
        "bounding box",
        "font",
        "font size",
        "text color",
    }

    def _filter(obj):
        # Case 1: list → filter each element
        if isinstance(obj, list):
            filtered_list = []
            for item in obj:
                # Remove image objects entirely
                if isinstance(item, dict) and item.get("type") == "image":
                    continue

                filtered_item = _filter(item)
                if filtered_item is not None:
                    filtered_list.append(filtered_item)

            return filtered_list

        # Case 2: dict → remove unwanted keys and recurse
        if isinstance(obj, dict):
            new_dict = {}
            for key, value in obj.items():
                if key in KEYS_TO_REMOVE:
                    continue

                filtered_value = _filter(value)
                if filtered_value is not None:
                    new_dict[key] = filtered_value

            return new_dict

        # Case 3: primitive → return as-is
        return obj

    return _filter(data)

