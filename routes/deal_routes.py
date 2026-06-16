import logging
from http import HTTPStatus
from flask import Blueprint,request, jsonify
from services.deal_service import DealService
from utils.validator import validate_deal, validate_search_query, validate_budget_query, validate_sort_query

deal_bp = Blueprint("deals", __name__)
logger = logging.getLogger(
    __name__
)

#a middleware hook that automatically triggers the function immediately before processing any HTTP request
@deal_bp.before_request
def log_and_count_incoming_traffic():
    """
    Hook execution paths globally to calculate total incoming traffic logs.
    """
    DealService.increment_metric(
        "total_requests"
    )
# -------------------------
# 1. CREATE DEAL
# -------------------------
@deal_bp.route("/", methods=["POST"])
def create_deal():

    data = request.get_json()

    # validation
    errors = validate_deal(data)
    if errors:
        return jsonify({"errors": errors}), 400

    deal = DealService.create_deal(data)

    return jsonify(deal.to_dict()), 201


# -------------------------
# 2. GET ALL DEALS
# -------------------------
@deal_bp.route("/", methods=["GET"])
def get_all_deals():

    deals = DealService.get_all_deals()

    return jsonify([
        deal.to_dict() for deal in deals
    ]), 200


# -------------------------
# 3. GET SINGLE DEAL
# -------------------------
@deal_bp.route(
    "/<int:deal_id>",
    methods=["GET"]
)
def get_deal(
    deal_id
):
    """
    Fetch a single deal by its primary key identifier.

    Args:
        deal_id (int): The unique primary key row identifier.

    Returns:
        tuple: A JSON response containing a single deal object map.
    """

    deal = (
        DealService.get_deal_by_id(
            deal_id
        )
    )

    if not deal:

        logger.error(
            f"Deal single fetch failed, "
            f"ID missing: {deal_id}"
        )

        DealService.increment_metric(
            "failed_requests"
        )

        return (
            jsonify(
                {
                    "message":
                    "Deal not found",
                    "status":
                    HTTPStatus.NOT_FOUND.phrase
                }
            ),
            HTTPStatus.NOT_FOUND
        )

    # 1. Increment persistent table view row metrics inside SQL database
    DealService.increment_deal_view(
        deal_id
    )
    # 2. Call your new method passing ONLY the integer ID
    DealService.add_recent_deal(
        deal.id
    )

    # 3. Increment successful global metrics inside tracking database
    DealService.increment_metric(
        "success_requests"
    )

    logger.info(
        f"Successfully fetched and "
        f"tracked single deal: {deal_id}"
    )

    return (
        jsonify(
            {
                "data":
                deal.to_dict(),
                "status":
                HTTPStatus.OK.phrase
            }
        ),
        HTTPStatus.OK
    )

# -------------------------
# 4. SEARCH DEALS
# -------------------------
@deal_bp.route(
    "/search",
    methods=["GET"]
)
def search_deals():
    """
    Search for travel deals based on query filters.

    Args:
        destination (str, optional): The destination location to filter by.
        platform (str, optional): The booking platform utilized for the search.
        travel_type (str, optional): The specific category of travel being searched.

    Returns:
        tuple: A JSON payload of matching deals or an error message alongside an HTTP status code.
    """


    destination = request.args.get(
        "destination"
    )

    platform = request.args.get(
        "platform"
    )

    travel_type = request.args.get(
        "travel_type"
    )

    validation_error = (
        validate_search_query(
            destination,
            platform,
            travel_type
        )
    )

    if validation_error:

        logger.warning(
            f"Invalid search request: "
            f"{validation_error}"
        )

        return (
            jsonify(
                {
                    "message":
                    validation_error
                }
            ),
            HTTPStatus.BAD_REQUEST
        )

    logger.info(
        "Search request received"
    )

    deals = (
        DealService.search_deals(
            destination,
            platform,
            travel_type
        )
    )

    return (
        jsonify(
            [
                deal.to_dict()
                for deal in deals
            ]
        ),
        HTTPStatus.OK
    )



# -------------------------
# 5. FILTER DEALS BY BUDGET
# -------------------------
@deal_bp.route(
    "/filter",
    methods=["GET"]
)
def filter_deals():
    """
    Filter travel deals based on budget range criteria.

    Args:
        min_price (str, optional): The lowest price point filter constraint.
        max_price (str, optional): The highest price point filter constraint.

    Returns:
        tuple: A JSON response with HTTP status code matching operation outcome.
    """

    min_price = request.args.get(
        "min_price"
    )

    max_price = request.args.get(
        "max_price"
    )

    validation_error = (
        validate_budget_query(
            min_price,
            max_price
        )
    )

    if validation_error:

        logger.warning(
            f"Invalid filter request: "
            f"{validation_error}"
        )

        return (
            jsonify(
                {
                    "message":
                    validation_error,
                    "status":
                    HTTPStatus.BAD_REQUEST.phrase
                }
            ),
            HTTPStatus.BAD_REQUEST
        )

    logger.info(
        "Filter budget request received"
    )

    deals = (
        DealService.filter_deals_by_budget(
            min_price,
            max_price
        )
    )

    return (
        jsonify(
            {
                "data": [
                    deal.to_dict()
                    for deal in deals
                ],
                "status":
                HTTPStatus.OK.phrase
            }
        ),
        HTTPStatus.OK
    )



# -------------------------
# 6. SORT DEALS BY PRICE
# -------------------------
@deal_bp.route(
    "/sort",
    methods=["GET"]
)
def sort_deals():
    """
    Sort travel deals using price fields and orders.

    Args:
        sort_by (str, optional): The targeted field name for sorting.
        order (str, optional): The sequence direction choice of asc or desc.

    Returns:
        tuple: A JSON response with HTTP status code matching operation outcome.
    """

    sort_by = request.args.get(
        "sort_by"
    )

    order = request.args.get(
        "order"
    )

    validation_error = (
        validate_sort_query(
            sort_by,
            order
        )
    )

    if validation_error:

        logger.warning(
            f"Invalid sort request: "
            f"{validation_error}"
        )

        return (
            jsonify(
                {
                    "message":
                    validation_error,
                    "status":
                    HTTPStatus.BAD_REQUEST.phrase
                }
            ),
            HTTPStatus.BAD_REQUEST
        )

    logger.info(
        "Sort deals request received"
    )

    deals = (
        DealService.sort_deals(
            sort_by,
            order
        )
    )

    return (
        jsonify(
            {
                "data": [
                    deal.to_dict()
                    for deal in deals
                ],
                "status":
                HTTPStatus.OK.phrase
            }
        ),
        HTTPStatus.OK
    )


# -------------------------
# 7. GET RECENTLY VIEWED DEALS
# -------------------------
@deal_bp.route(
    "/recent",
    methods=["GET"]
)
def get_recent_deals():

    deal = (
        DealService.get_recent_deal()
    )

    if not deal:
        return (
            jsonify(
                {
                    "message":
                    "No recently viewed deal found"
                }
            ),
            404
        )

    return (
        jsonify(
            deal.to_dict()
        ),
        200
    )



# -------------------------
# 8. UPDATE A DEAL
# -------------------------
@deal_bp.route(
    "/<int:deal_id>",
    methods=["PUT"]
)
def update_travel_deal(
    deal_id
):
    """
    Modify an active travel arrangement item mapping within records.

    Args:
        deal_id (int): The primary key identifier of the targeted resource.

    Returns:
        tuple: A JSON response with HTTP status code matching operation outcome.
    """

    payload = (
        request.get_json()
    )

    validation_errors = (
        validate_deal(
            payload,
            is_update=True
        )
    )

    if validation_errors:

        logger.warning(
            f"Validation failed for deal "
            f"update request: {deal_id}"
        )

        DealService.increment_metric(
            "failed_requests"
        )

        return (
            jsonify(
                {
                    "message":
                    validation_errors,
                    "status":
                    HTTPStatus.BAD_REQUEST.phrase
                }
            ),
            HTTPStatus.BAD_REQUEST
        )

    updated_deal = (
        DealService.update_deal(
            deal_id,
            payload
        )
    )

    if not updated_deal:

        logger.error(
            f"Deal update failed, "
            f"ID not found: {deal_id}"
        )

        DealService.increment_metric(
            "failed_requests"
        )

        return (
            jsonify(
                {
                    "message":
                    "Target deal not found",
                    "status":
                    HTTPStatus.NOT_FOUND.phrase
                }
            ),
            HTTPStatus.NOT_FOUND
        )

    logger.info(
        f"Successfully updated travel "
        f"deal record: {deal_id}"
    )

    DealService.increment_metric(
        "success_requests"
    )

    return (
        jsonify(
            {
                "data":
                updated_deal.to_dict(),
                "status":
                HTTPStatus.OK.phrase
            }
        ),
        HTTPStatus.OK
    )


# -------------------------
# 9. DELETE A DEAL
# -------------------------
@deal_bp.route(
    "/<int:deal_id>",
    methods=["DELETE"]
)
def delete_travel_deal(
    deal_id
):
    """
    Purge an unwanted travel record row fully out from execution databases.

    Args:
        deal_id (int): The primary key identifier of the targeted resource.

    Returns:
        tuple: A JSON response with HTTP status code matching operation outcome.
    """

    was_deleted = (
        DealService.delete_deal(
            deal_id
        )
    )

    if not was_deleted:

        logger.error(
            f"Attempted deletion missed, "
            f"ID absent from records: {deal_id}"
        )

        DealService.increment_metric(
            "failed_requests"
        )

        return (
            jsonify(
                {
                    "message":
                    "Resource missing",
                    "status":
                    HTTPStatus.NOT_FOUND.phrase
                }
            ),
            HTTPStatus.NOT_FOUND
        )

    logger.info(
        f"Successfully wiped travel "
        f"deal out from repository: {deal_id}"
    )

    DealService.increment_metric(
        "success_requests"
    )

    return (
        jsonify(
            {
                "message":
                "Deal successfully deleted",
                "status":
                HTTPStatus.OK.phrase
            }
        ),
        HTTPStatus.OK
    )


# -------------------------
# 10. GET POPULAR DEALS
# -------------------------
@deal_bp.route(
    "/popular",
    methods=["GET"]
)
def get_popular_deals():
    """
    Fetch trending deal elements displaying premium internal traffic records.

    Returns:
        tuple: A JSON response with HTTP status code matching operation outcome.
    """

    logger.info(
        "Popular trending deal profiles "
        "request received"
    )

    popular_list = (
        DealService.get_popular_deals()
    )

    # Log successful operation metric to the persistent tracker database
    DealService.increment_metric(
        "success_requests"
    )

    return (
        jsonify(
            {
                "data": [
                    deal.to_dict()
                    for deal in popular_list
                ],
                "status":
                HTTPStatus.OK.phrase
            }
        ),
        HTTPStatus.OK
    )

# -------------------------
# 11. GET API STATISTICS
# -------------------------
@deal_bp.route(
    "/stats",
    methods=["GET"]
)
def get_api_statistics():
    """
    Expose granular service health analytics data and request tallies.
    """
    stats_summary = (
        DealService.get_system_statistics()
    )

    logger.info(
        "Usage metric analytics extracted"
    )

    # Increment success metric right before sending the final status
    DealService.increment_metric(
        "success_requests"
    )

    return (
        jsonify(
            {
                "data": stats_summary,
                "status": HTTPStatus.OK.phrase
            }
        ),
        HTTPStatus.OK
    )