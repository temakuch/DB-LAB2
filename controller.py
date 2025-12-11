from model import Model
from view import View
from functools import wraps
from psycopg2.errors import StringDataRightTruncation


def catch_db_error(option):
    @wraps(option)
    def inner(self, *args, **kwargs):
        try:
            option(self, *args, **kwargs)
        except (IndexError, StringDataRightTruncation, ValueError, AssertionError) as e:
            print(f"\n Known DB error: {type(e).__name__} — {e}\n")
            self.view.output_error_message(str(e))
        except Exception as e:
            print(f"\n Unexpected error in {option.__name__}: {type(e).__name__} — {e}\n")
            self.view.output_error_message(f"Unexpected error: {e}")
    return inner


class Controller:
    def __init__(self):
        self.model = Model()
        self.view = View()

        self.available = {
            "create": {
                "customer": self.create_customer,
                "freelancer": self.create_freelancer,
                "vacancy": self.create_vacancy,
                "application": self.create_application,
            },
            "read": {
                "customers": self.read,
                "freelancers": self.read,
                "vacancies": self.read,
                "applications": self.read,
            },
            "update": {
                "customer": self.update_customer,
                "freelancer": self.update_freelancer,
                "vacancy": self.update_vacancy,
                "application": self.update_application,
            },
            "delete": {
                "customer": self.delete_customer,
                "freelancer": self.delete_freelancer,
                "vacancy": self.delete_vacancy,
                "application": self.delete_application,
            },
            "generate_data (Task 2)": {
                "generate_customers": self.task_generate_customers,
                "generate_freelancers": self.task_generate_freelancers,
                "generate_vacancies": self.task_generate_vacancies,
                "generate_applications": self.task_generate_applications,
            },
            "search_data (Task 3)": {
                "search_vacancies_by_cost": self.task3_search_vacancies,
                "search_freelancers_by_stack": self.task3_search_freelancers,
                "search_complex_applications": self.task3_search_applications,
            },
        }

    def run(self):
        while True:
            chosen_mode_viewer, chosen_mode = self.view.show_menu()
            if not chosen_mode_viewer:
                self.model.disconnect()
                break
            
            chosen_option_viewer, chosen_option = chosen_mode_viewer()
            args_or_command = chosen_option_viewer()

            self.available[chosen_mode][chosen_option](args_or_command)

    @catch_db_error
    def create_customer(self, args):
        name, date_reg = args
        if self.model.create_customer(name, date_reg):
            self.view.output_success(f"Customer '{name}' created")


    @catch_db_error
    def create_freelancer(self, args):
        name, stack, rate = args
        if self.model.create_freelancer(name, stack, rate):
            self.view.output_success(f"Freelancer '{name}' created")

    @catch_db_error
    def create_vacancy(self, args):
        d_create, d_dead, cost, c_id = args
        if self.model.create_vacancy(d_create, d_dead, cost, c_id):
            self.view.output_success("Vacancy created")

    @catch_db_error
    def create_application(self, args):
        f_id, v_id = args
        if self.model.create_application(f_id, v_id):
            self.view.output_success("Application created")

    def read(self, read_from):
        original_name = read_from

        table_map = {
            "customers": "customer",
            "freelancers": "freelancer",
            "vacancies": "vacancy",
            "applications": "freelancer_vacancy"
        }
        
        db_table_name = table_map.get(read_from, read_from)

        table = self.model.read(db_table_name)
        view_key = db_table_name 
        
        self.view.output_table(table, view_key)

    @catch_db_error
    def update_customer(self, args):
        c_id, field, new_value = args 
        affected = self.model.update_field("customer", c_id, field, new_value)
        
        if affected:
            self.view.output_success(f"Customer {c_id} updated")
        else:
            self.view.output_error_message(f"Customer {c_id} not found")

    @catch_db_error
    def update_freelancer(self, args):
        f_id, field, new_value = args
        affected = self.model.update_field("freelancer", f_id, field, new_value)
        
        if affected:
            self.view.output_success(f"Freelancer {f_id} updated")
        else:
            self.view.output_error_message(f"Freelancer {f_id} not found")

    @catch_db_error
    def update_vacancy(self, args):
        v_id, field, new_value = args  
        affected = self.model.update_field("vacancy", v_id, field, new_value)
        
        if affected:
            self.view.output_success(f"Vacancy {v_id} updated")
        else:
            self.view.output_error_message(f"Vacancy {v_id} not found")

    @catch_db_error
    def update_application(self, args):
        app_id, field, new_value = args
        
        affected = self.model.update_field("freelancer_vacancy", app_id, field, new_value)
        
        if affected:
            self.view.output_success(f"Application {app_id} updated")
        else:
            self.view.output_error_message(f"Application {app_id} not found")

    @catch_db_error
    def delete_customer(self, rec_id):
        affected = self.model.delete("customer", rec_id)
        if affected: self.view.output_success(f"Customer {rec_id} deleted")
        else: self.view.output_error_message(f"Customer {rec_id} not found")

    @catch_db_error
    def delete_freelancer(self, rec_id):
        affected = self.model.delete("freelancer", rec_id)
        if affected: self.view.output_success(f"Freelancer {rec_id} deleted")
        else: self.view.output_error_message(f"Freelancer {rec_id} not found")

    @catch_db_error
    def delete_vacancy(self, rec_id):
        affected = self.model.delete("vacancy", rec_id)
        if affected: self.view.output_success(f"Vacancy {rec_id} deleted")
        else: self.view.output_error_message(f"Vacancy {rec_id} not found")

    @catch_db_error
    def delete_application(self, rec_id):
        affected = self.model.delete("freelancer_vacancy", rec_id)
        if affected: self.view.output_success(f"Application {rec_id} deleted")
        else: self.view.output_error_message(f"Application {rec_id} not found")

    @catch_db_error
    def task_generate_customers(self, n):
        print(f"[TASK2] Generating {n} customers...")
        created = self.model.generate_customers(n)
        print(f"[TASK2] Customers inserted: {created}")

    @catch_db_error
    def task_generate_freelancers(self, n):
        print(f"[TASK2] Generating {n} freelancers...")
        created = self.model.generate_freelancers(n)
        print(f"[TASK2] Freelancers inserted: {created}")

    @catch_db_error
    def task_generate_vacancies(self, n):
        print(f"[TASK2] Generating {n} vacancies...")
        created = self.model.generate_vacancies(n)
        print(f"[TASK2] Vacancies inserted: {created}")

    @catch_db_error
    def task_generate_applications(self, n):
        print(f"[TASK2] Generating {n} applications...")
        created = self.model.generate_applications(n)
        print(f"[TASK2] Applications inserted: {created}")

    @catch_db_error
    def task3_search_vacancies(self, args):
        min_cost, cust_name = args
        table, ms = self.model.search_vacancies(min_cost, cust_name)
        self.view.output_table(table, "vacancy")
        print(f"[TIME] Query executed in {ms:.2f} ms")

    @catch_db_error
    def task3_search_freelancers(self, args):
        stack, max_rate = args
        table, ms = self.model.search_freelancers(stack, max_rate)
        self.view.output_table(table, "freelancer")
        print(f"[TIME] Query executed in {ms:.2f} ms")

    @catch_db_error
    def task3_search_applications(self, args):
        cust_name, stack = args
        table, ms = self.model.search_complex_applications(cust_name, stack)
        self.view.output_table(table, "freelancer_vacancy")
        print(f"[TIME] Query executed in {ms:.2f} ms")