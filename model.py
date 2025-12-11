import time
import random
from datetime import date, timedelta
from sqlalchemy import create_engine, Column, Integer, String, Date, ForeignKey, desc, or_
from sqlalchemy.orm import sessionmaker, relationship, declarative_base
from sqlalchemy.sql import func

# 1. Налаштування бази даних та ORM
DATABASE_URL = "postgresql://postgres:1234@localhost:5432/postgres"

Base = declarative_base()

class Customer(Base):
    __tablename__ = 'customer'
    
    id = Column(Integer, primary_key=True)
    name = Column(String)
    date_of_registration = Column(Date)

    vacancies = relationship("Vacancy", back_populates="customer", cascade="all, delete-orphan")

class Freelancer(Base):
    __tablename__ = 'freelancer'
    
    id = Column(Integer, primary_key=True)
    name = Column(String)
    stack = Column(String) 
    rate = Column(Integer)
    
    applications = relationship("FreelancerVacancy", back_populates="freelancer", cascade="all, delete-orphan")

class Vacancy(Base):
    __tablename__ = 'vacancy'
    
    id = Column(Integer, primary_key=True)
    date_of_creation = Column(Date)
    date_of_deadline = Column(Date)
    cost = Column(Integer)
    customer_id = Column(Integer, ForeignKey('customer.id'))

    customer = relationship("Customer", back_populates="vacancies")
    applications = relationship("FreelancerVacancy", back_populates="vacancy", cascade="all, delete-orphan")

class FreelancerVacancy(Base):
    __tablename__ = 'freelancer_vacancy'
    
    id = Column(Integer, primary_key=True)
    freelancer_id = Column(Integer, ForeignKey('freelancer.id'))
    vacancy_id = Column(Integer, ForeignKey('vacancy.id'))

    freelancer = relationship("Freelancer", back_populates="applications")
    vacancy = relationship("Vacancy", back_populates="applications")


class Model:
    def __init__(self):
        self.engine = create_engine(DATABASE_URL, echo=False)
        
        Base.metadata.create_all(self.engine)

        self.Session = sessionmaker(bind=self.engine)
        self.session = self.Session()

        self.models_map = {
            "customer": Customer,
            "freelancer": Freelancer,
            "vacancy": Vacancy,
            "freelancer_vacancy": FreelancerVacancy
        }

    def disconnect(self):
        if self.session:
            self.session.close()


    def create_customer(self, name, date_of_registration):
        try:
            new_customer = Customer(name=name, date_of_registration=date_of_registration)
            self.session.add(new_customer)
            self.session.commit()
            return 1
        except Exception as e:
            self.session.rollback()
            print(f"[Error] Create Customer: {e}")
            return 0

    def create_freelancer(self, name, stack, rate):
        try:
            new_freelancer = Freelancer(name=name, stack=stack, rate=rate)
            self.session.add(new_freelancer)
            self.session.commit()
            return 1
        except Exception as e:
            self.session.rollback()
            print(f"[Error] Create Freelancer: {e}")
            return 0

    def create_vacancy(self, date_of_creation, date_of_deadline, cost, customer_id):
        try:
            new_vacancy = Vacancy(
                date_of_creation=date_of_creation,
                date_of_deadline=date_of_deadline,
                cost=cost,
                customer_id=customer_id
            )
            self.session.add(new_vacancy)
            self.session.commit()
            return 1
        except Exception as e:
            self.session.rollback()
            print(f"[Error] Create Vacancy: {e}")
            return 0

    def create_application(self, freelancer_id, vacancy_id):
        try:
            new_app = FreelancerVacancy(freelancer_id=freelancer_id, vacancy_id=vacancy_id)
            self.session.add(new_app)
            self.session.commit()
            return 1
        except Exception as e:
            self.session.rollback()
            print(f"[Error] Create Application: {e}")
            return 0

    def read(self, table_name):
        try:
            if table_name == "customer":
                return self.session.query(Customer.id, Customer.name, Customer.date_of_registration)\
                    .order_by(Customer.id).all()
            
            elif table_name == "freelancer":
                return self.session.query(Freelancer.id, Freelancer.name, Freelancer.stack, Freelancer.rate)\
                    .order_by(Freelancer.id).all()
            
            elif table_name == "vacancy":
                return self.session.query(
                    Vacancy.id, Vacancy.cost, Vacancy.date_of_creation, Vacancy.date_of_deadline, Customer.name.label("customer_name")
                ).join(Customer).order_by(Vacancy.id).all()
            
            elif table_name == "freelancer_vacancy":
                return self.session.query(
                    FreelancerVacancy.id, Freelancer.name, Vacancy.cost, Customer.name
                ).join(Freelancer).join(Vacancy).join(Customer, Vacancy.customer_id == Customer.id)\
                .order_by(FreelancerVacancy.id).all()
            
            else:
                print(f"[ERROR] Unknown table {table_name}")
                return []
        except Exception as e:
            print(f"[Error] Read: {e}")
            return []

    def update_field(self, table_name, record_id, field, new_value):
        if table_name not in self.models_map:
            raise ValueError(f"Unknown table {table_name}")
        
        ModelClass = self.models_map[table_name]
        
        try:
            count = self.session.query(ModelClass).filter(ModelClass.id == record_id).update({field: new_value})
            self.session.commit()
            return count
        except Exception as e:
            self.session.rollback()
            print(f"[Error] Update field: {e}")
            return 0

    def delete(self, table_name, record_id):
        if table_name not in self.models_map:
            print(f"[ERROR] Unknown table {table_name}")
            return 0
        
        ModelClass = self.models_map[table_name]
        try:
            count = self.session.query(ModelClass).filter(ModelClass.id == record_id).delete()
            self.session.commit()
            return count
        except Exception as e:
            self.session.rollback()
            print(f"[Error] Delete: {e}")
            return 0

    def _random_string(self, length=5):
        return "".join([chr(65 + int(random.random() * 26)) for _ in range(length)])

    def generate_customers(self, n: int):
        try:
            customers = []
            for _ in range(n):
                name = self._random_string(5)
                reg_date = date.today() - timedelta(days=random.randint(0, 1000))
                customers.append(Customer(name=name, date_of_registration=reg_date))
            
            self.session.add_all(customers)
            self.session.commit()
            return len(customers)
        except Exception as e:
            self.session.rollback()
            print(e)
            return 0

    def generate_freelancers(self, n: int):
        stacks = ['Python', 'Java', 'JavaScript', 'C++', 'Go', 'PHP']
        try:
            freelancers = []
            for _ in range(n):
                name = self._random_string(4)
                stack = random.choice(stacks)
                rate = random.randint(10, 100)
                freelancers.append(Freelancer(name=name, stack=stack, rate=rate))
            
            self.session.add_all(freelancers)
            self.session.commit()
            return len(freelancers)
        except Exception as e:
            self.session.rollback()
            print(e)
            return 0

    def generate_vacancies(self, n: int):
        cust_ids = [res[0] for res in self.session.query(Customer.id).all()]
        if not cust_ids:
            print("[ERROR] Cannot generate vacancies: no customers exist.")
            return 0
        
        try:
            vacancies = []
            for _ in range(n):
                c_date = date.today() - timedelta(days=random.randint(0, 30))
                d_date = date.today() + timedelta(days=random.randint(0, 60))
                cost = random.randint(500, 5500)
                c_id = random.choice(cust_ids)
                vacancies.append(Vacancy(date_of_creation=c_date, date_of_deadline=d_date, cost=cost, customer_id=c_id))
            
            self.session.add_all(vacancies)
            self.session.commit()
            return len(vacancies)
        except Exception as e:
            self.session.rollback()
            print(e)
            return 0

    def generate_applications(self, n: int):
        f_ids = [res[0] for res in self.session.query(Freelancer.id).all()]
        v_ids = [res[0] for res in self.session.query(Vacancy.id).all()]
        
        if not f_ids or not v_ids:
            print("[ERROR] Need both freelancers and vacancies.")
            return 0

        try:
            apps = []
            for _ in range(n):
                apps.append(FreelancerVacancy(
                    freelancer_id=random.choice(f_ids),
                    vacancy_id=random.choice(v_ids)
                ))
            self.session.add_all(apps)
            self.session.commit()
            return len(apps)
        except Exception as e:
            self.session.rollback()
            print(e)
            return 0

    def search_vacancies(self, min_cost, customer_name_part):
        t0 = time.time()
        
        query = self.session.query(
            Vacancy.id, 
            Vacancy.cost, 
            Vacancy.date_of_creation, 
            Vacancy.date_of_deadline, 
            Customer.name
        ).join(Customer).filter(Vacancy.cost >= min_cost)

        if customer_name_part and customer_name_part != '-' and customer_name_part != '':
            query = query.filter(Customer.name.like(f"%{customer_name_part}%"))
            
        rows = query.order_by(desc(Vacancy.cost)).all()
        
        ms = (time.time() - t0) * 1000
        return rows, ms

    def search_freelancers(self, stack_filter, max_rate):
        t0 = time.time()
        
        query = self.session.query(
            Freelancer.id, Freelancer.name, Freelancer.stack, Freelancer.rate
        ).filter(Freelancer.rate <= max_rate)

        if stack_filter and stack_filter != '-' and stack_filter != '':
            query = query.filter(Freelancer.stack == stack_filter)
            
        rows = query.order_by(Freelancer.rate).all()
        
        ms = (time.time() - t0) * 1000
        return rows, ms

    def search_complex_applications(self, customer_name_part, freelancer_stack):
        t0 = time.time()
        
        query = self.session.query(
            FreelancerVacancy.id, 
            Freelancer.name.label("freelancer"), 
            Vacancy.cost, 
            Customer.name.label("customer")
        ).join(Freelancer).join(Vacancy).join(Customer)

        # Фільтри
        if customer_name_part and customer_name_part != '-' and customer_name_part != '':
            query = query.filter(Customer.name.like(f"%{customer_name_part}%"))
            
        if freelancer_stack and freelancer_stack != '-' and freelancer_stack != '':
            query = query.filter(Freelancer.stack == freelancer_stack)
            
        rows = query.order_by(desc(Vacancy.cost)).all()
        
        ms = (time.time() - t0) * 1000
        return rows, ms