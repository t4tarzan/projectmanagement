from sqlalchemy import Column, DateTime, Integer, MetaData, Table, create_engine, event
from sqlalchemy.orm import declared_attr, declarative_base, sessionmaker, configure_mappers, registry
from datetime import datetime
import re
import os
import sys

# Naming convention for constraints
convention = {
    "ix": 'ix_%(column_0_label)s',
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s"
}

# Create metadata with naming convention
metadata = MetaData(naming_convention=convention)

# Create a base class for all database models
class CustomBase:
    """Custom base class for all models."""
    
    @declared_attr
    def __tablename__(cls):
        """
        Generate __tablename__ automatically based on class name.
        Converts CamelCase to snake_case and adds 's' for pluralization.
        """
        # Convert CamelCase to snake_case
        name = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', cls.__name__)
        name = re.sub('([a-z0-9])([A-Z])', r'\1_\2', name).lower()
        # Add 's' for pluralization if not already plural
        if not name.endswith('s'):
            name += 's'
        return name
    
    # Common columns for all models
    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

# Create a custom registry to track model classes
model_registry = {}

def register_model(cls):
    """Decorator to register model classes with the metadata."""
    model_registry[cls.__name__] = cls
    return cls

# Create the declarative base with our custom base class and metadata
Base = declarative_base(metadata=metadata, cls=CustomBase)

def import_all_models():
    """Import all models to ensure they are registered with SQLAlchemy."""
    # Import all models in the correct order to avoid circular imports
    from app.models.user import User  # noqa: F401
    from app.models.project import Project, ProjectMember  # noqa: F401
    from app.models.task import Task, Label, TaskLabel  # noqa: F401
    from app.models.comment import Comment  # noqa: F401
    
    # Get all model classes that inherit from Base
    model_classes = []
    for name, obj in list(sys.modules['app.models.user'].__dict__.items()) + \
                     list(sys.modules['app.models.project'].__dict__.items()) + \
                     list(sys.modules['app.models.task'].__dict__.items()) + \
                     list(sys.modules['app.models.comment'].__dict__.items()):
        try:
            if isinstance(obj, type) and issubclass(obj, Base) and obj != Base and obj != CustomBase:
                model_classes.append(obj)
        except TypeError:
            continue
    
    print("\n=== Imported Models ===")
    for model in model_classes:
        print(f"- {model.__name__} (table: {getattr(model, '__tablename__', 'N/A')}): "
              f"Has table: {hasattr(model, '__table__')}")
    
    return model_classes

def init_db(database_url=None):
    """Initialize the database and create all tables."""
    # Import all models first
    model_classes = import_all_models()
    
    # Manually register all models with the metadata
    print("\n=== Registering Models with Metadata ===")
    for model in model_classes:
        if hasattr(model, '__table__'):
            table = model.__table__
            if table.key not in Base.metadata.tables:
                table.metadata = Base.metadata
                Base.metadata._add_table(table.key, table.schema, table)
                print(f"✅ Registered table: {table.key}")
    
    # Configure mappers after all models are imported
    print("\n=== Configuring Mappers ===")
    configure_mappers()
    
    # Print registered tables
    print("\n=== Registered Tables in Metadata ===")
    for table_name, table in Base.metadata.tables.items():
        print(f"Table: {table_name}")
        for column in table.columns:
            print(f"  Column: {column.name} ({column.type}" + 
                  (" [PK]" if column.primary_key else "") + 
                  (" [FK]" if column.foreign_keys else "") + ")")
    
    # Create tables if database URL is provided
    if database_url:
        print(f"\n=== Creating tables in {database_url} ===")
        engine = create_engine(database_url)
        
        # Create all tables
        Base.metadata.create_all(engine)
        
        # Verify tables were created
        with engine.connect() as conn:
            from sqlalchemy import text
            result = conn.execute(text("SELECT name FROM sqlite_master WHERE type='table';"))
            tables = [row[0] for row in result]
            print("\nTables in database:", tables)
            
            # Check for expected tables
            expected_tables = {'users', 'projects', 'project_members', 'tasks', 'labels', 'task_labels', 'comments'}
            missing_tables = expected_tables - set(tables)
            
            if missing_tables:
                print(f"❌ Missing tables: {missing_tables}")
            else:
                print("✅ All expected tables were created!")
    
    return Base.metadata

# Initialize models when this module is imported
print("\n=== Initializing Database Models ===")
import_all_models()
configure_mappers()

# Export the base class and metadata for use in models
__all__ = ['Base', 'metadata', 'init_db']
