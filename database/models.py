from datetime import date

from pycparser.c_ast import Default
from sqlalchemy import Column, DateTime, Integer, String, Boolean, Text, Date, func, Float, exists, select
from sqlalchemy.orm import Session
from .database import Base

class Staff(Base):
    __tablename__ = "staff"
    id = Column(Integer, primary_key=True)
    matricule = Column(String(255), unique=True, nullable=False)
    name = Column(String(255), unique=True, nullable=False)
    salary = Column(Float, nullable=False)
    debute = Column(Date, nullable=False)
    ending = Column(Date, default=None) 
    anciennete = Column(Integer, nullable=False)
    contract_type = Column(String(255), nullable=False)
    post = Column(String(255), nullable=False)
    degree = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    contract_ending = Column(Date, nullable=False)
    dossier = Column(String(500), nullable=False)

    # Add your own fields
    def to_row(self, attrs):
        return [getattr(self, attr) for attr in attrs]

    @classmethod
    def create(
        cls, db: Session,matricule: str, name: str, salary: float, debute: str, ending: str, post: str, degree:str,
        contract_type: str, contract_ending: str, is_active: bool, dossier: str, anciennete: int
    ):
        staff = cls(
            matricule=matricule,
            name=name,
            salary=salary,
            debute=debute,
            ending=ending,
            contract_type=contract_type,
            contract_ending=contract_ending,
            is_active=is_active,
            dossier=dossier, 
            anciennete=anciennete,
            post=post,
            degree=degree
        )
        db.add(staff)
        db.commit()
        db.refresh(staff)
        return staff
    
    @classmethod
    def get_all(cls, db: Session):
        return db.query(cls).all()

    @classmethod
    def get_names(cls, db: Session):
        result = db.query(cls.name).distinct().all()
        return [row[0] for row in result]
    
    @classmethod
    def get_dossier(cls, db: Session, id:int):
        return db.query(cls).filter(cls.id == id).first().dossier
    
    @classmethod
    def get_by_filter(
        cls,
        db: Session,
        name: str = None,
        salary: float = None,
        salary_op: str = None,
        anciennete: int = None,
        anciennete_op: str = None,
        contract_type: str = None,
        post: str = None,
        degree: str = None,
        is_active: bool = None
    ):
        query = db.query(cls)
        filters = []

        # Salary filter
        if salary is not None and salary_op in {"gt", "lt", "gte", "lte", "eq", "ne"}:
            col = getattr(cls, "salary")
            filters.append(getattr(col, f"__{salary_op}__")(salary))

        # Anciennete filter
        if anciennete is not None and anciennete_op in {"gt", "lt", "gte", "lte", "eq", "ne"}:
            col = getattr(cls, "anciennete")
            filters.append(getattr(col, f"__{anciennete_op}__")(anciennete))

        # Other exact-match filters
        if contract_type is not None:
            filters.append(cls.contract_type == contract_type)

        if post is not None:
            filters.append(cls.post == post)

        if degree is not None:
            filters.append(cls.degree == degree)

        if is_active is not None:
            filters.append(cls.is_active == is_active)

        if name is not None:
            filters.append(cls.name.like(f"%{name}%"))

        data = query.filter(*filters).all()
        return data
    
    @classmethod
    def get_contract_dates(cls, db: Session, date:Date):
        return db.query(cls).filter(cls.contract_ending == date).all()

    @classmethod
    def get_contract_ended(cls, db: Session, date:Date):
        return db.query(cls).filter(cls.contract_ending < date).all()

    @classmethod
    def update(
        cls, db: Session, notif_id: int, **kwargs
    ):
        staff = db.query(cls).filter_by(id=notif_id).first()
        if staff:
            for key, value in kwargs.items():
                if hasattr(staff, key):
                    setattr(staff, key, value)
            db.commit()
            db.refresh(staff)
        return staff
    
    @classmethod
    def delete(cls, db: Session, notif_id: int):
        staff = db.query(cls).filter_by(id=notif_id).first()
        if staff:
            db.delete(staff)
            db.commit()
        return staff
    
    @classmethod
    def get_columns(cls, db: Session, column_name: str):
        if not hasattr(cls, column_name):
            return
        col = getattr(cls, column_name)
        
        data = db.query(col).filter(col != None).all()
        return [row[0] for row in data]
    
    @classmethod
    def get_dash_info(cls, db: Session):
        result = db.query(
            func.count().label('total_rows'),
            func.sum(cls.salary).label('total_salary'),
            func.min(cls.salary).label('min_salary'),
            func.max(cls.salary).label('max_salary')
        ).one()

        return {
            "Nombre d'employee": result.total_rows,
            'Total salaires': result.total_salary,
            'min salaire': result.min_salary,
            'max salaire': result.max_salary
        }

    @classmethod
    def can_delete_setting(cls, db: Session, column_name, value):
        if not hasattr(cls, column_name):
            return
        col = getattr(cls, column_name)

        statement = select(exists().where(col == value))
        result = db.execute(statement).scalar()

        return result

class Equipment(Base):
    __tablename__ = "equipments"
    id = Column(Integer, primary_key=True)
    storage_code = Column(String(255), unique=True, nullable=False)
    name = Column(String(255), nullable=False)
    family = Column(String(255), nullable=False)
    price = Column(Float, nullable=False)
    state = Column(String(255), nullable=False)
    fournisseur = Column(String(255), nullable=False)
    date_aquisition = Column(Date, nullable=False, default=date.today())
    linked_to = Column(String(255), nullable=False)
    # Add your own fields

    @classmethod
    def create(
        cls, db: Session, storage_code: str, name: str, family: str, price: float, 
        state: str, fournisseur: str, linked_to: str):
        equipment = cls(
            storage_code=storage_code, name=name, family=family, price=price, 
            state=state, fournisseur=fournisseur, linked_to=linked_to
        )
        db.add(equipment)
        db.commit()
        db.refresh(equipment)
        return equipment
    
    @classmethod
    def get_all(cls, db: Session):
        return db.query(cls).all()
    
    @classmethod
    def get_by_filter(cls, db: Session, name: str = None, price: float = None, price_op: str = None,
                      family: str = None, fournisseur: str = None, 
                      state: str = None, linked_to: str = None):
        query = db.query(cls)
        filters = []

        # Salary filter
        if price is not None and price_op in {"gt", "lt", "gte", "lte", "eq", "ne"}:
            col = getattr(cls, "price")
            filters.append(getattr(col, f"__{price_op}__")(price))

        if family is not None:
            filters.append(cls.family == family)

        if fournisseur is not None:
            filters.append(cls.fournisseur == fournisseur)

        if state is not None:
            filters.append(cls.state == state)

        if linked_to is not None:
            filters.append(cls.linked_to == linked_to)

        if name is not None:
            filters.append(cls.name.like(f"%{name}%"))

        data = query.filter(*filters).all()
        return data

    @classmethod
    def update(
        cls, db: Session, notif_id: int, **kwargs
    ):
        equipment = db.query(cls).filter_by(id=notif_id).first()
        if equipment:
            for key, value in kwargs.items():
                if hasattr(equipment, key):
                    setattr(equipment, key, value)
            db.commit()
            db.refresh(equipment)
        return equipment
    
    @classmethod
    def delete(cls, db: Session, notif_id: int):
        equipment = db.query(cls).filter_by(id=notif_id).first()
        if equipment:
            db.delete(equipment)
            db.commit()
        return equipment
    
    @classmethod
    def get_columns(cls, db: Session, column_name: str):
        if not hasattr(cls, column_name):
            return
        col = getattr(cls, column_name)
        
        data = db.query(col).filter(col.isnot(None)).all()
        return [row[0] for row in data]

    @classmethod
    def get_dash_info(cls, db: Session):
        result = db.query(
            func.count().label('total_rows'),
            func.sum(cls.price).label('total_prices'),
            func.min(cls.price).label('min_price'),
            func.max(cls.price).label('max_price')
        ).one()

        return {
            "Nombre d'item": result.total_rows,
            'Total prix': result.total_prices,
            'min prix': result.min_price,
            'max prix': result.max_price
        }

    @classmethod
    def can_delete_setting(cls, db: Session, column_name, value):
        if not hasattr(cls, column_name):
            return
        col = getattr(cls, column_name)

        statement = select(exists().where(col == value))
        result = db.execute(statement).scalar()

        return result

    def __iter__(self):
        # iterate over the columns in order
        for column in self.__table__.columns:
            yield getattr(self, column.name)

class Vehicle(Base):
    __tablename__ = "vehicles"
    id = Column(Integer, primary_key=True)
    code = Column(String(255), unique=True, nullable=False)
    plate_number = Column(String(255), nullable=False)
    series_number = Column(String(255), nullable=False)
    buy_price = Column(Float, nullable=False)
    sell_price = Column(Float, default=None)
    in_service = Column(Boolean, nullable=False)
    end_insurance = Column(Date, nullable=False)
    price_insurance = Column(Float, nullable=False)
    end_visite_technique = Column(Date, nullable=False)
    price_visite_technique = Column(Float, nullable=False)
    end_vignette = Column(Date, nullable=False)
    price_vignette = Column(Float, nullable=False)
    dossier = Column(String(500), nullable=False)
    # Add your own fields

    def to_row(self, attrs):
        return [getattr(self, attr) for attr in attrs]

    @classmethod
    def create(
        cls, db: Session, code: str, plate_number: str, series_number: str, buy_price: float, 
        sell_price: float, in_service: bool, end_insurance: str, price_insurance: float, 
        end_visite_technique: str, price_visite_technique: float, end_vignette: str, 
        price_vignette: float, dossier: str):
        vehicle = cls(
            code=code, plate_number=plate_number, series_number=series_number, buy_price=buy_price, 
            sell_price=sell_price, in_service=in_service, end_insurance=end_insurance, 
            price_insurance=price_insurance, end_visite_technique=end_visite_technique, 
            price_visite_technique=price_visite_technique, end_vignette=end_vignette, 
            price_vignette=price_vignette, dossier=dossier
        )
        db.add(vehicle)
        db.commit()
        db.refresh(vehicle)
        return vehicle
    
    @classmethod
    def get_all(cls, db: Session):
        return db.query(cls).all()
    
    @classmethod
    def get_by_filter(cls, db: Session, plate_number: str=None, buy_price: float=None, buy_price_op: str=None,
                      sell_price: float=None, sell_price_op: str=None,
                      insurance_date: Date=None, visite_technique_date: Date=None, vignette_date: Date=None,
                      in_service: bool=None):
        query = db.query(cls)
        filters = []

        if plate_number is not None:
            filters.append(cls.plate_number.like(f"{plate_number}%"))

        if buy_price is not None and buy_price_op in {"gt", "lt", "gte", "lte", "eq", "ne"}:
            col = getattr(cls, "buy_price")
            filters.append(getattr(col, f"__{buy_price_op}__")(buy_price))

        if insurance_date is not None:
            filters.append(cls.end_insurance >= insurance_date)

        if visite_technique_date is not None:
            filters.append(cls.end_visite_technique >= visite_technique_date)

        if vignette_date is not None:
            filters.append(cls.end_vignette >= vignette_date)

        if in_service is not None:
            filters.append(cls.in_service == in_service)

        data = query.filter(*filters).all()
        return data

    @classmethod
    def get_dossier(cls, db: Session, id:int):
        return db.query(cls).filter(cls.id == id).first().dossier

    @classmethod
    def update(
        cls, db: Session, notif_id: int, **kwargs
    ):
        vehicle = db.query(cls).filter_by(id=notif_id).first()
        if vehicle:
            for key, value in kwargs.items():
                if hasattr(vehicle, key):
                    setattr(vehicle, key, value)
            db.commit()
            db.refresh(vehicle)
        return vehicle
    
    @classmethod
    def delete(cls, db: Session, notif_id: int):
        vehicle = db.query(cls).filter_by(id=notif_id).first()
        if vehicle:
            db.delete(vehicle)
            db.commit()
        return vehicle
    
    @classmethod
    def get_columns(cls, db: Session, column_name: str):
        if not hasattr(cls, column_name):
            return
        col = getattr(cls, column_name)
        
        data = db.query(col).filter(col.isnot(None)).all()
        return [row[0] for row in data]
    
    @classmethod
    def get_insurance_dates(cls, db: Session, end_date: Date):
        return db.query(cls).filter(cls.end_insurance==end_date).all()
    
    @classmethod
    def get_tech_inspection_dates(cls, db: Session, end_date: Date):
        return db.query(cls).filter(cls.end_visite_technique==end_date).all()
    
    @classmethod
    def get_vignette_dates(cls, db: Session, end_date: Date):
        return db.query(cls).filter(cls.end_vignette==end_date).all()

    @classmethod
    def get_insurance_ended(cls, db: Session, end_date: Date):
        return db.query(cls).filter(cls.end_insurance < end_date).all()

    @classmethod
    def get_tech_inspection_ended(cls, db: Session, end_date: Date):
        return db.query(cls).filter(cls.end_visite_technique < end_date).all()

    @classmethod
    def get_vignette_ended(cls, db: Session, end_date: Date):
        return db.query(cls).filter(cls.end_vignette < end_date).all()

    @classmethod
    def get_dash_info(cls, db: Session):
        result = db.query(
            func.count().label('total_rows'),
            func.sum(cls.buy_price).label('total_buy_price'),
            func.sum(cls.sell_price).label('total_sell_price'),
            func.max(cls.buy_price).label('max_buy_price'),
            func.min(cls.buy_price).label('min_buy_price'),
            func.max(cls.sell_price).label('max_sell_price'),
            func.min(cls.sell_price).label('min_sell_price'),
            func.min(cls.end_vignette).label('nearest_vignette'),
            func.min(cls.end_insurance).label('nearest_insurance'),
            func.min(cls.end_visite_technique).label('nearest_visite_technique')
        ).one()

        return {
            'Nombre de vehicle': result.total_rows,
            "total prix d'achat": result.total_buy_price,
            'total prix de vente': result.min_sell_price,
            "max prix d'achat": result.max_buy_price,
            "min prix d'achat": result.min_buy_price,
            "max prix de vente": result.max_sell_price,
            "min prix de vente": result.min_sell_price,
            "prochaine vignette": result.nearest_vignette,
            "prochaine assurance": result.nearest_insurance,
            "prochaine visite technique": result.nearest_visite_technique
        }
    


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True)
    title = Column(String, nullable=False)
    message = Column(Text, nullable=False)
    is_sent = Column(Boolean, default=False)
    created_at = Column(DateTime, default=func.now())
    due_date = Column(DateTime, default=func.now())
    bg = Column(Boolean, default=False)

    @classmethod
    def add_notification(cls, db: Session, title: str, message: str, due_date: Date, bg: bool= False):
        notification = cls(title=title, message=message, due_date=due_date, bg = bg)
        db.add(notification)
        db.commit()
        db.refresh(notification)
        return notification
    
    @classmethod
    def get_all(cls, db: Session):
        return db.query(cls).order_by(cls.created_at.desc()).all()
    
    @classmethod
    def get_notif_to_send(cls, db: Session):
        return db.query(cls).filter(cls.is_sent==False).order_by(cls.created_at.desc()).all()
    
    @classmethod
    def update_sent(cls, db: Session):
        notification = db.query(cls).filter(cls.is_sent==False).all()
        if notification:
            for notif in notification:
                notif.is_sent = True
                db.commit()
                db.refresh(notif)
        return notification
    
    @classmethod
    def delete(cls, db: Session, notif_id: int):
        notification = db.query(cls).filter(cls.id==notif_id).first()
        if notification:
            db.delete(notification)
            db.commit()
        return notification

    @classmethod
    def get_dash_info(cls, db: Session):
        result = db.query(cls).order_by(cls.due_date).limit(7).all()
        return result

    @classmethod
    def delete_all(cls, db:Session):
        db.query(cls).delete()
        db.commit()

class Settings(Base):
    __tablename__ = "settings"

    id = Column(Integer, primary_key=True)
    contract_type = Column(String(255), unique=True)
    post = Column(String(255), unique=True)
    degree = Column(String(255), unique=True)
    fournisseur = Column(String(255), unique=True)
    state = Column(String(255), unique=True)
    family = Column(String(255), unique=True)

    @classmethod
    def get_columns(cls, db: Session, column_name: str, search_word: str=""):
        if not hasattr(cls, column_name):
            return
        col = getattr(cls, column_name)
        
        data = db.query(col).filter(col.isnot(None)).filter(col.like(f"%{search_word}%")).all()
        return [row[0] for row in data]
    
    @classmethod
    def add(cls, db: Session, column_name: str, value):
        if not hasattr(cls, column_name):
            return
        
        data = cls()
        setattr(data, column_name, value)
        db.add(data)
        db.commit()
        db.refresh(data)
        return data

    @classmethod
    def delete(cls, db: Session, column_name: str, value):
        if not hasattr(cls, column_name):
            return
        
        col = getattr(cls, column_name)
        data = db.query(cls).filter(col == value).first()
        if data:
            db.delete(data)
            db.commit()
        return data