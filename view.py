from typing import Callable, Union
from tabulate import tabulate


class View:

    def __init__(self):
        self.available_commands_menus: dict = {
            "create": self.show_menu_create,
            "read": self.show_menu_read,
            "update": self.show_menu_update,
            "delete": self.show_menu_delete,
            "generate_data (Task 2)": self.show_task2_menu,
            "search_data (Task 3)": self.show_task3_menu,
            "quit": None,
        }

        self.available_create: dict = {
            "customer": self.show_create_customer,
            "freelancer": self.show_create_freelancer,
            "vacancy": self.show_create_vacancy,
            "application": self.show_create_application, # freelancer_vacancy
        }

        self.available_read: dict = {
            "customers": self.show_read_customers,
            "freelancers": self.show_read_freelancers,
            "vacancies": self.show_read_vacancies,
            "applications": self.show_read_applications,
        }

        self.available_update: dict = {
            "customer": self.show_update_customer,
            "freelancer": self.show_update_freelancer,
            "vacancy": self.show_update_vacancy,
            "application": self.show_update_application, 
        }

        self.available_delete: dict = {
            "customer": self.show_delete_customer,
            "freelancer": self.show_delete_freelancer,
            "vacancy": self.show_delete_vacancy,
            "application": self.show_delete_application,
        }

        self.available_task2: dict = {
            "generate_customers": self.show_task2_generate_customers,
            "generate_freelancers": self.show_task2_generate_freelancers,
            "generate_vacancies": self.show_task2_generate_vacancies,
            "generate_applications": self.show_task2_generate_applications,
        }

        self.available_task3: dict = {
            "search_vacancies_by_cost": self.show_task3_search_vacancies,
            "search_freelancers_by_stack": self.show_task3_search_freelancers,
            "search_complex_applications": self.show_task3_search_applications,
        }


        self.table_headers: dict = {
            "customer": ("id", "name", "date_of_registration"),
            "freelancer": ("id", "name", "stack", "rate"),
            "vacancy": ("id", "cost", "created", "deadline", "customer_name"),
            "freelancer_vacancy": ("id", "freelancer", "vacancy_cost", "customer"),
        }


    def output_table(self, table, table_name):
        print("\n\n")
        if not table:
            print("[INFO] Table is empty or no results found.")
            return

        print(
            tabulate(
                [[field.strip() if isinstance(field, str) else field for field in row] for row in table],
                headers=self.table_headers.get(table_name, ()),
                tablefmt="grid"
            )
        )

    @staticmethod
    def output_error_message(msg="!Incorrect input!"):
        print(f"\n{msg}\n")

    @staticmethod
    def output_success(msg="Operation successful"):
        print(f"\n[SUCCESS] {msg}\n")


    @staticmethod
    def _output_options(options_dict: dict, amount_of_tabs: int, title: str) -> None:
        options = tuple(options_dict.keys())
        tab_string = "\t" * amount_of_tabs
        print(f"\n{tab_string}=== {title} ===\n")
        for index, option in enumerate(options):
            print(f"{tab_string}{index + 1}. {option}")
        print()

    @staticmethod
    def _handle_wrong_input(options: dict) -> Union[Callable, str]:
        while True:
            try:
                user_in = input("Input number of the option: ").strip()
                if not user_in.isdigit():
                    raise ValueError
                
                keys = tuple(options.keys())
                option = keys[int(user_in) - 1]
                return options[option]
            except (IndexError, ValueError):
                print("There is no such option, please try again")

    @staticmethod
    def _get_key_by_value(dct: dict, value):
        keys = tuple(dct.keys())
        values = tuple(dct.values())
        try:
            index = values.index(value)
            return keys[index]
        except ValueError:
            return None


    def show_menu(self) -> tuple[Callable, str]:
        self._output_options(
            self.available_commands_menus,
            amount_of_tabs=0,
            title="MAIN MENU"
        )
        response = self._handle_wrong_input(self.available_commands_menus)
        return response, self._get_key_by_value(self.available_commands_menus, response)


    def show_menu_create(self) -> tuple[Callable, str]:
        self._output_options(
            self.available_create,
            amount_of_tabs=1,
            title="CREATE MENU"
        )
        response = self._handle_wrong_input(self.available_create)
        return response, self._get_key_by_value(self.available_create, response)

    @staticmethod
    def show_create_customer():
        name = input("Enter customer name: ")
        date_reg = input("Enter registration date (YYYY-MM-DD): ")
        return name, date_reg

    @staticmethod
    def show_create_freelancer():
        name = input("Enter freelancer name: ")
        stack = input("Enter stack (e.g. Python, Java): ")
        rate = input("Enter rate (integer): ")
        return name, stack, rate

    @staticmethod
    def show_create_vacancy():
        date_create = input("Enter creation date (YYYY-MM-DD): ")
        date_dead = input("Enter deadline date (YYYY-MM-DD): ")
        cost = input("Enter cost: ")
        customer_id = input("Enter customer ID: ")
        return date_create, date_dead, cost, customer_id

    @staticmethod
    def show_create_application():
        f_id = input("Enter freelancer ID: ")
        v_id = input("Enter vacancy ID: ")
        return f_id, v_id


    def show_menu_read(self):
        self._output_options(
            self.available_read,
            amount_of_tabs=1,
            title="READ MENU"
        )
        response = self._handle_wrong_input(self.available_read)
        return response, self._get_key_by_value(self.available_read, response)

    @staticmethod
    def show_read_customers():
        return "customer"

    @staticmethod
    def show_read_freelancers():
        return "freelancer"

    @staticmethod
    def show_read_vacancies():
        return "vacancy"

    @staticmethod
    def show_read_applications():
        return "freelancer_vacancy"


    def show_menu_update(self):
        self._output_options(
            self.available_update,
            amount_of_tabs=1,
            title="UPDATE MENU"
        )
        response = self._handle_wrong_input(self.available_update)
        return response, self._get_key_by_value(self.available_update, response)

    def show_update_customer(self):
        c_id = input("Enter customer ID to update: ")
        change_options = {
            "change_name": "name",
            "change_date": "date_of_registration"
        }
        self._output_options(change_options, 2, "Choose field to change")
        field_key = self._handle_wrong_input(change_options)
        new_value = input("Enter new value: ")
        return c_id, field_key, new_value

    def show_update_freelancer(self):
        f_id = input("Enter freelancer ID to update: ")
        change_options = {
            "change_name": "name",
            "change_stack": "stack",
            "change_rate": "rate"
        }
        self._output_options(change_options, 2, "Choose field to change")
        field_key = self._handle_wrong_input(change_options)
        new_value = input("Enter new value: ")
        return f_id, field_key, new_value

    def show_update_vacancy(self):
        v_id = input("Enter vacancy ID to update: ")
        change_options = {
            "change_cost": "cost",
            "change_deadline": "date_of_deadline",
            "change_customer": "customer_id"
        }
        self._output_options(change_options, 2, "Choose field to change")
        field_key = self._handle_wrong_input(change_options)
        new_value = input("Enter new value: ")
        return v_id, field_key, new_value

    def show_update_application(self):
        app_id = input("Enter application (freelancer_vacancy) ID to update: ")
        change_options = {
            "change_freelancer_id": "freelancer_id",
            "change_vacancy_id": "vacancy_id"
        }
        self._output_options(change_options, 2, "Choose field to change")
        field_key = self._handle_wrong_input(change_options)
        new_value = input("Enter new value: ")
        return app_id, field_key, new_value


    def show_menu_delete(self):
        self._output_options(
            self.available_delete,
            amount_of_tabs=1,
            title="DELETE MENU"
        )
        response = self._handle_wrong_input(self.available_delete)
        return response, self._get_key_by_value(self.available_delete, response)

    @staticmethod
    def show_delete_customer():
        return input("Enter customer ID: ")

    @staticmethod
    def show_delete_freelancer():
        return input("Enter freelancer ID: ")

    @staticmethod
    def show_delete_vacancy():
        return input("Enter vacancy ID: ")

    @staticmethod
    def show_delete_application():
        return input("Enter application ID: ")


    def show_task2_menu(self) -> tuple[Callable, str]:
        self._output_options(
            self.available_task2,
            amount_of_tabs=1,
            title="GENERATOR MENU"
        )
        response = self._handle_wrong_input(self.available_task2)
        return response, self._get_key_by_value(self.available_task2, response)

    @staticmethod
    def _get_n_records(entity_name):
        while True:
            try:
                n = int(input(f"Enter number of {entity_name} to generate: ").strip())
                if n <= 0: raise ValueError
                return n
            except ValueError:
                print("Please input a positive integer.")

    def show_task2_generate_customers(self):
        return self._get_n_records("customers")

    def show_task2_generate_freelancers(self):
        return self._get_n_records("freelancers")

    def show_task2_generate_vacancies(self):
        return self._get_n_records("vacancies")

    def show_task2_generate_applications(self):
        return self._get_n_records("applications")


    def show_task3_menu(self):
        self._output_options(
            self.available_task3,
            amount_of_tabs=1,
            title="SEARCH MENU"
        )
        response = self._handle_wrong_input(self.available_task3)
        return response, self._get_key_by_value(self.available_task3, response)

    @staticmethod
    def show_task3_search_vacancies():
        print("\n--- Search Vacancies by Cost & Customer ---")
        min_cost = input("Enter minimum cost: ")
        cust_name = input("Enter customer name pattern (or '-' for all): ")
        if cust_name == '-': cust_name = ''
        return min_cost, cust_name

    @staticmethod
    def show_task3_search_freelancers():
        print("\n--- Search Freelancers by Stack & Rate ---")
        stack = input("Enter stack (e.g. Python) or '-' for all: ")
        max_rate = input("Enter maximum rate: ")
        if stack == '-': stack = ''
        return stack, max_rate

    @staticmethod
    def show_task3_search_applications():
        print("\n--- Complex Search: Applications by Customer & Stack ---")
        cust_name = input("Enter customer name pattern (or '-' for all): ")
        stack = input("Enter freelancer stack (or '-' for all): ")
        if cust_name == '-': cust_name = ''
        if stack == '-': stack = ''
        return cust_name, stack