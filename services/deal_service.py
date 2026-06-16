from sqlalchemy import desc

from database.models import db, TravelDeal, ApiMetric
from utils.recent_deals import RECENT_DEALS
import logging


class DealService:

    @staticmethod
    def increment_metric(
        key_name
    ):
        """
        Atomically increment targeted system utilization analytics records.
        """
        metric = ApiMetric.query.filter_by(
            metric_key=key_name
        ).first()

        if not metric:
            metric = ApiMetric(
                metric_key=key_name,
                metric_value=0
            )
            db.session.add(metric)

        metric.metric_value += 1
        db.session.commit()

        
    @staticmethod
    def create_deal(data):
        deal = TravelDeal(
            destination=data["destination"],
            price=data["price"],
            platform=data["platform"],
            rating=data["rating"],
            travel_type=data["travel_type"]
        )

        db.session.add(deal)
        db.session.commit()
        return deal

    @staticmethod
    def get_all_deals():
        return TravelDeal.query.all()

    @staticmethod
    def get_deal_by_id(deal_id):
        return TravelDeal.query.get(deal_id)


    @staticmethod
    def search_deals(
        destination=None,
        platform=None,
        travel_type=None
    ):
        """
        search deals based on query parameters
        """


        query = TravelDeal.query

        if destination:

            query = query.filter(
                TravelDeal.destination.ilike(
                    f"%{destination}%"
                )
            )

        if platform:

            query = query.filter(
                TravelDeal.platform.ilike(
                    f"%{platform}%"
                )
            )

        if travel_type:

            query = query.filter(
                TravelDeal.travel_type.ilike(
                    travel_type
                )
            )

        return query.all()
   
    @staticmethod
    def filter_deals_by_budget(
        min_price,
        max_price
    ):
        """
        Filter travel deals within a target budget range.

        Args:
            min_price (str/float): Optional floor limit for the price range.
            max_price (str/float): Optional ceiling limit for the price range.

        Returns:
            list: Collection of matching Deal objects within the price range.
        """

      
        deals = TravelDeal.query.all()

        parsed_min = (
            float(min_price)
            if min_price
            else 0.0
        )

        parsed_max = (
            float(max_price)
            if max_price
            else float("inf")
        )

        filtered_deals = [
            deal
            for deal in deals
            if (
                parsed_min <=
                deal.price <=
                parsed_max
            )
        ]

        return filtered_deals



    @staticmethod
    def sort_deals(
        sort_by,
        order
    ):
        """
        Sort travel deals by a specific field and direction.

        Args:
            sort_by (str): The dictionary field key to sort items by.
            order (str): The direction determining ascending or descending sequence.

        Returns:
            list: A newly sorted collection of Deal objects.
        """

       
        deals = TravelDeal.query.all()

        # Default fallback settings if parameters are empty
        field = (
            sort_by.strip().lower()
            if sort_by
            else "price"
        )

        direction = (
            order.strip().lower()
            if order
            else "asc"
        )

        is_reverse = (
            direction == "desc"
        )

        # Sort dynamically using standard python sorting tools
        sorted_deals = sorted(
            deals,
            key=lambda deal: getattr(
                deal,
                field,
                0.0
            ),
            reverse=is_reverse
        )

        return sorted_deals
    
    
    @staticmethod
    def add_recent_deal(deal_id):
        """
        Store recently viewed deal
        """

        if deal_id in RECENT_DEALS:
            RECENT_DEALS.remove(deal_id)

        RECENT_DEALS.appendleft(deal_id)

    @staticmethod
    def get_recent_deal():
        """
        Return latest viewed deal
        """

        if not RECENT_DEALS:
            return None

        latest_deal_id = RECENT_DEALS[0]

        return TravelDeal.query.get(
            latest_deal_id
        )


    @staticmethod
    def update_deal(
        deal_id,
        update_data
    ):
        """
        Apply data changes to a specific record row inside the database.

        Args:
            deal_id (int): The primary key database ID of the target deal.
            update_data (dict): The fields to overwrite on the target deal.

        Returns:
            TravelDeal: The updated SQLAlchemy object, or None if not found.
        """

        deal = (
            TravelDeal.query.get(
                deal_id
            )
        )

        if not deal:
            return None

        # Dynamically apply values safely
        if "destination" in update_data:

            deal.destination = (
                update_data["destination"]
            )

            # Track destination metrics for usage statistics
            DealService.increment_metric(
                f"search_dest_"
                f"{update_data['destination'].lower()}"
            )

        if "platform" in update_data:
            deal.platform = (
                update_data["platform"]
            )

        if "price" in update_data:
            deal.price = (
                update_data["price"]
            )

        if "rating" in update_data:
            deal.rating = (
                update_data["rating"]
            )

        if "travel_type" in update_data:
            deal.travel_type = (
                update_data["travel_type"]
            )

        db.session.commit()

        return deal
    
    @staticmethod
    def delete_deal(
        deal_id
    ):
        """
        Safely wipe out targeted deal profiles from persistent database instances.

        Args:
            deal_id (int): The primary key database ID of the target deal.

        Returns:
            bool: True if the deletion succeeded, or False if the ID is missing.
        """

        deal = (
            TravelDeal.query.get(
                deal_id
            )
        )

        if not deal:
            return False

        db.session.delete(deal)

        db.session.commit()

        return True


    @staticmethod
    def get_popular_deals():
        """
        Retrieve popular travel records sorted based on internal view logs.

        Returns:
            list: A collection containing up to 5 peak view counted deals.
        """

        # Fetch matching record rows exhibiting peak view activity count values
        popular_deals = (
            TravelDeal.query.order_by(
                desc(
                    TravelDeal.view_count
                )
            )
            .limit(5)
            .all()
        )

        return popular_deals
    
 

    @staticmethod
    def increment_deal_view(
        deal_id
    ):
        """
        Atomically increment the view count property of a unique travel deal record.

        Args:
            deal_id (int): The primary key database ID of the viewed deal.

        Returns:
            None
        """

        deal = (
            TravelDeal.query.get(
                deal_id
            )
        )

        if deal:

            # Add +1 directly to this specific row instance
            deal.view_count += 1

            # Save the change permanently into your SQLite file
            db.session.commit()
    @staticmethod
    def get_system_statistics():
        """
        Synthesize usage logs, error boundaries, and top-searched values.
        """
        metrics = ApiMetric.query.all()
        metrics_map = {
            m.metric_key: m.metric_value
            for m in metrics
        }

        # Find the absolute most frequently set or searched location string
        dest_metrics = [
            (k, v)
            for k, v in metrics_map.items()
            if k.startswith("search_dest_")
        ]

        top_destination = "None"
        if dest_metrics:
            top_destination = max(
                dest_metrics,
                key=lambda x: x[1]
            )[0].replace("search_dest_", "")

        # Fetch matching record row exhibiting peak view activity count values
        top_deal_row = TravelDeal.query.order_by(
            desc(TravelDeal.view_count)
        ).first()

        top_deal_id = (
            top_deal_row.id
            if top_deal_row
            else None
        )

        return {
            "total_requests": metrics_map.get("total_requests", 0),
            "successful_requests": metrics_map.get("success_requests", 0),
            "failed_requests": metrics_map.get("failed_requests", 0),
            "most_searched_destination": top_destination,
            "most_viewed_deal_id": top_deal_id
        }