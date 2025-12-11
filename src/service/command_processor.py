from src.service.station_service import StationService

class CommandProcessor:
    def __init__(self):
        self.station_service = StationService()

    def process_command(self, line):
        parts = line.strip().split()
        if not parts:
            return

        command = parts[0]

        if command == "BALANCE":
            # BALANCE <METROCARD_NUMBER> <BALANCE_IN_THE_METROCARD>
            card_number = parts[1]
            balance = int(parts[2])
            self.station_service.register_card(card_number, balance)
        
        elif command == "CHECK_IN":
            # CHECK_IN <METROCARD_NUMBER> <PASSENGER_TYPE> <FROM_STATION>
            card_number = parts[1]
            passenger_type = parts[2]
            from_station = parts[3]
            self.station_service.check_in(card_number, passenger_type, from_station)
        
        elif command == "PRINT_SUMMARY":
            self.station_service.print_summary()
