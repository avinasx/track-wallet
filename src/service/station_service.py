from src.constants import Charges, Config, StationName, PassengerType
from src.model.metro_card import MetroCard

class StationService:
    def __init__(self):
        self.metro_cards = {}  # card_number -> MetroCard
        # Track passenger journey status: card_number -> boolean (True if inside, expecting return)
        # Actually, the problem says "return journey". So if I check in at A, I am at B. Next check in at B is return.
        # But wait, "If a senior citizen travels from Central to Airport... If the same citizen travels back to Central station... return journey".
        # So I need to track the last station or "is_return_journey" possibility.
        # Let's track: card_number -> last_station. 
        # If current_station != last_station, it MIGHT be a return journey.
        # But we also need to know if it's a "single trip" or "return trip" completion.
        # "If the same citizen passes a third time on the same day, it will be treated as a new single journey".
        # So the state resets after a return journey.
        # State: card_number -> has_active_single_trip (Boolean)
        self.passenger_journey_state = {} 
        
        # summary data
        # station_name -> { "collection": int, "discount": int, "passengers": { type: count } }
        self.station_stats = {
            StationName.CENTRAL: {"collection": 0, "discount": 0, "passengers": {}},
            StationName.AIRPORT: {"collection": 0, "discount": 0, "passengers": {}}
        }

    def get_or_create_card(self, card_number, balance):
        if card_number not in self.metro_cards:
            self.metro_cards[card_number] = MetroCard(card_number, balance)
        else:
            # In case BALANCE command appears again or update needed? 
            # Problem implies BALANCE command comes first for all cards possibly, or mixed.
            # "BALANCE <METROCARD_NUMBER> <BALANCE_IN_THE_METROCARD>"
            # We should probably just update if exists or create.
            # But usually BALANCE is initialization. Let's start with create if not exists.
             pass
        return self.metro_cards[card_number]

    def register_card(self, card_number, balance):
        self.metro_cards[card_number] = MetroCard(card_number, balance)

    def check_in(self, card_number, passenger_type, station_name):
        card = self.metro_cards.get(card_number)
        if not card:
            # Should not happen based on assumptions "All passengers should have a MetroCard" 
            # but we might need to handle auto-creation if BALANCE wasn't called? 
            # Instructions say "BALANCE ... CHECK_IN ...". We can assume card exists or create it with 0 balance logic if missing?
            # Let's assume it exists from BALANCE command.
            return

        # Determine charges and discount
        charge = self._get_charge(passenger_type)
        discount = 0
        
        # Check for return journey eligibility
        # A return journey happens if the user has an active single trip.
        # The problem doesn't explicitly check for stations matching, but implies "return from Airport back to Central".
        # We can assume if they are in state "has_active_single_trip", this is the return leg.
        # Reset state after return.
        if self.passenger_journey_state.get(card_number):
            # It is a return journey
            discount = int(charge * Config.RETURN_DISCOUNT_PERCENT)
            charge = charge - discount
            self.passenger_journey_state[card_number] = False # Reset state
        else:
            # Single journey start
            self.passenger_journey_state[card_number] = True

        # Calculate cost
        cost_to_pay = charge
        
        # Check balance and recharge if needed
        transaction_fee = 0
        if card.get_balance() < cost_to_pay:
            required_amount = cost_to_pay - card.get_balance()
            card.add_balance(required_amount)
            transaction_fee = int(required_amount * Config.RECHARGE_FEE_PERCENT)
        
        card.deduct_balance(cost_to_pay)
        
        # Update station stats
        stats = self.station_stats[station_name]
        stats["collection"] += cost_to_pay + transaction_fee
        stats["discount"] += discount
        
        # Update passenger count
        # "if the same passenger travels twice, the count is 2"
        p_counts = stats["passengers"]
        p_counts[passenger_type] = p_counts.get(passenger_type, 0) + 1

    def _get_charge(self, passenger_type):
        if passenger_type == PassengerType.ADULT:
            return Charges.ADULT
        elif passenger_type == PassengerType.SENIOR_CITIZEN:
            return Charges.SENIOR_CITIZEN
        elif passenger_type == PassengerType.KID:
            return Charges.KID
        return 0

    def print_summary(self):
        self._print_station_summary(StationName.CENTRAL)
        self._print_station_summary(StationName.AIRPORT)

    def _print_station_summary(self, station_name):
        stats = self.station_stats[station_name]
        print(f"TOTAL_COLLECTION {station_name} {stats['collection']} {stats['discount']}")
        
        # Sort passengers
        # "descending order of the passenger count. If ... same value ... ascending order of the passenger type"
        # We sort by (-count, type)
        
        sorted_passengers = sorted(
            stats["passengers"].items(),
            key=lambda item: (-item[1], item[0])
        )
        
        print("PASSENGER_TYPE_SUMMARY")
        for p_type, count in sorted_passengers:
            print(f"{p_type} {count}")
