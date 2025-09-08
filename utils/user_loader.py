import csv
import os
from itertools import cycle

class CSVLoader:
    def __init__(self, filename: str, round_robin: bool = False):
        """
        Initialize loader with a CSV filename.
        :param round_robin: If True, users will be reused in cycle instead of popping.
        """
        self.csv_path = os.path.join(os.getcwd(), "CSV", filename)
        self.user_list = []
        self.round_robin = round_robin
        self._cycler = None

    def load_user(self):
        with open(self.csv_path, newline='', encoding="utf-8") as csvfile:
            reader = csv.DictReader(csvfile)  #delimiter="\t" for tab
            self.user_list = [row for row in reader]

        if not self.user_list:
            raise ValueError(f"No rows found in {self.csv_path}")

        if self.round_robin:
            from itertools import cycle
            self._cycler = cycle(self.user_list)

        #print(f"Loaded {len(self.user_list)} users from {self.csv_path}")

    def get_user(self):
        if not self.user_list:
            self.load_user()

        if self.round_robin:
            return next(self._cycler)
        else:
            return self.user_list.pop()
