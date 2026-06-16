ALLOWED_TRAVEL_TYPES = ["Budget", "Luxury", "Adventure", "Family"]

# Validation functions for travel deals
def validate_deal(
    data,
    is_update=False
):
    """
    Validate deal properties during resource creation and updates.

    Args:
        data (dict): Payload structure map containing key value specifications.
        is_update (bool): Optimization flag bypass to allow partial field updates.

    Returns:
        list: Collection of string warnings detailing encountered integrity errors.
    """

    errors = []

    # --- DESTINATION ---
    # Validate only if present during an update, or validate always during creation
    if (
        "destination" in data or
        not is_update
    ):

        if (
            not data.get("destination") or
            data["destination"].strip() == ""
        ):
            errors.append(
                "destination cannot be empty"
            )

    # --- PRICE ---
    if (
        "price" in data or
        not is_update
    ):

        if (
            "price" not in data or
            data["price"] <= 0
        ):
            errors.append(
                "price must be positive"
            )

    # --- RATING ---
    if (
        "rating" in data or
        not is_update
    ):

        if (
            "rating" not in data or
            not (1 <= data["rating"] <= 5)
        ):
            errors.append(
                "rating must be between 1 and 5"
            )

    # --- TRAVEL TYPE ---
    if (
        "travel_type" in data or
        not is_update
    ):

        current_type = (
            data.get("travel_type", "")
            .strip()
            .lower()
        )

        allowed_lowercased = [
            t.lower()
            for t in ALLOWED_TRAVEL_TYPES
        ]

        if (
            current_type
            not in
            allowed_lowercased
        ):
            errors.append(
                "travel_type must be Budget, "
                "Luxury, Adventure, or Family"
            )

    return errors



# Validation for search queries
def validate_search_query(
    destination,
    platform,
    travel_type
):
    """
    Validate incoming search parameters.

    Args:
        destination (str): The target location for the deal search.
        platform (str): The booking platform name to validate.
        travel_type (str): The category of travel to check.

    Returns:
        str: An error message string if validation fails, or None if valid.
    """

    if (
        not destination and
        not platform and
        not travel_type
    ):
        return (
            "At least one search "
            "parameter is required"
        )

    if travel_type:

        # Convert the allowed types list to lowercase for an accurate comparison
        allowed_lowercased = [
            t.lower()
            for t in ALLOWED_TRAVEL_TYPES
        ]

        if (
            travel_type.strip().lower()
            not in
            allowed_lowercased
        ):
            return (
                "Invalid travel type"
            )

    return None

# Validation for budget filter queries
def validate_budget_query(
    min_price,
    max_price
):
    """
    Validate incoming budget filter parameters.

    Args:
        min_price (str/float): The minimum price parameter from request.
        max_price (str/float): The maximum price parameter from request.

    Returns:
        str: An error message string if validation fails, or None if valid.
    """

    try:
        parsed_min = None
        parsed_max = None

        if min_price:

            parsed_min = float(min_price)

            if parsed_min < 0:
                return (
                    "min_price cannot be negative"
                )

        if max_price:

            parsed_max = float(max_price)

            if parsed_max < 0:
                return (
                    "max_price cannot be negative"
                )

        if (
            parsed_min is not None and
            parsed_max is not None
        ):

            if parsed_max < parsed_min:
                return (
                    "max_price cannot be "
                    "smaller than min_price"
                )

    except ValueError:
        return (
            "Price parameters "
            "must be valid numbers"
        )

    return None


# Validation for sorting queries
def validate_sort_query(
    sort_by,
    order
):
    """
    Validate incoming sorting parameters.

    Args:
        sort_by (str): The field name requested for sorting.
        order (str): The direction of the sort order.

    Returns:
        str: An error message string if validation fails, or None if valid.
    """

    # We only allow the 'price' field for this endpoint
    if (
        sort_by and
        sort_by.strip().lower() != "price"
    ):
        return (
            "Invalid sorting field"
        )

    # We only allow 'asc' or 'desc' values
    if order:

        normalized_order = (
            order.strip().lower()
        )

        if (
            normalized_order
            not in
            ["asc", "desc"]
        ):
            return (
                "Invalid sorting order"
            )

    return None
