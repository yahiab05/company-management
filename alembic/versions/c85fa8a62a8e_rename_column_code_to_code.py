"""rename column Code to code

Revision ID: c85fa8a62a8e
Revises: b660e5eac6a9
Create Date: 2025-06-29 15:56:08.435112

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c85fa8a62a8e'
down_revision: Union[str, None] = 'b660e5eac6a9'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column('vehicles', 'Code', new_column_name='code')



def downgrade() -> None:
    op.alter_column('vehicles', 'code', new_column_name='Code')
