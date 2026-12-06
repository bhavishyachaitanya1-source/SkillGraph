
from sqlalchemy import text
from app.database import engine

with engine.begin() as connection:

    # Add user_id without deleting existing profile records
    connection.execute(text("""
        ALTER TABLE user_profiles
        ADD COLUMN IF NOT EXISTS user_id INTEGER
    """))

    # Add foreign key relationship
    connection.execute(text("""
        DO $$
        BEGIN
            IF NOT EXISTS (
                SELECT 1
                FROM information_schema.table_constraints
                WHERE constraint_name = 'fk_user_profiles_user_id'
                AND table_name = 'user_profiles'
            ) THEN
                ALTER TABLE user_profiles
                ADD CONSTRAINT fk_user_profiles_user_id
                FOREIGN KEY (user_id) REFERENCES users(id);
            END IF;
        END $$;
    """))

    # Ensure one profile per login account
    connection.execute(text("""
        CREATE UNIQUE INDEX IF NOT EXISTS
        ix_user_profiles_user_id_unique
        ON user_profiles(user_id)
    """))

print("Profile-user relationship added successfully!")
