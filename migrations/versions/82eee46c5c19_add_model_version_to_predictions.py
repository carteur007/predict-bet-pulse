"""add_prediction_model_version_to_predictions

Revision ID: 82eee46c5c19
Revises:
Create Date: 2025-09-02 23:37:01.281728

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "82eee46c5c19"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    op.add_column(
        "predictions", sa.Column("prediction_model_version", sa.String(), nullable=True)
    )
    # Set default value for existing records
    op.execute(
        "UPDATE predictions SET prediction_model_version = 'v1.0' WHERE prediction_model_version IS NULL"
    )


def downgrade():
    op.drop_column("predictions", "prediction_model_version")
