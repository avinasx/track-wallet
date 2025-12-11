import sys
from src.service.command_processor import CommandProcessor

def main():
    if len(sys.argv) != 2:
        # Should we handle no args? The problem says "taking the location to the text file as parameter"
        return

    input_file = sys.argv[1]
    processor = CommandProcessor()

    try:
        with open(input_file, 'r') as f:
            for line in f:
                processor.process_command(line)
    except FileNotFoundError:
        print(f"File not found: {input_file}")

if __name__ == "__main__":
    main()