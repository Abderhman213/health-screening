from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field

Frequency = Literal["no", "Sometimes", "Frequently", "Always"]


class RegisterIn(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    age: int | None = Field(default=None, ge=18, le=100)
    sex: Literal["male", "female"] | None = None


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    email: str
    role: str
    age: int | None = None
    sex: str | None = None
    consented_at: datetime | None = None


class Answers(BaseModel):
    """Only questions whose answers exist in the training data (BRFSS + UCI Obesity Levels)."""
    age: int = Field(ge=18, le=100)
    sex: Literal["male", "female"]
    height_cm: float = Field(ge=120, le=230)
    weight_kg: float = Field(ge=30, le=300)
    smoking: Literal["never", "former", "current"]
    physically_active: bool
    heavy_alcohol: bool
    general_health: int = Field(ge=1, le=5, description="1 excellent .. 5 poor")
    kidney_disease: bool
    diabetes_known: bool | None = None  # None = doesn't know
    high_cholesterol: bool | None = None
    poor_mental_days: int | None = Field(default=None, ge=0, le=30, description="days of poor mental health (stress, depression, emotional problems) in the past 30")
    depression_known: bool | None = None  # ever told by a doctor: depression; None = doesn't know
    family_history_overweight: bool
    high_calorie_food_often: bool
    vegetables_freq: int = Field(ge=1, le=3, description="1 never .. 3 always")
    main_meals: int = Field(ge=1, le=4)
    snacking: Frequency
    water_litres: int = Field(ge=1, le=3, description="1 <1L .. 3 >2L")
    monitors_calories: bool
    activity_days: int = Field(ge=0, le=3, description="0 none .. 3 4-5 days/week")
    screen_hours: int = Field(ge=0, le=2, description="0 0-2h .. 2 >5h")
    alcohol_freq: Frequency
    transport: Literal["Walking", "Bike", "Public_Transportation", "Automobile", "Motorbike"]


class Factor(BaseModel):
    feature: str
    label: str
    value: float | str | None
    impact: float


class PredictionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    condition: str
    risk_score: float
    risk_level: str
    top_factors: list[Factor]


class ScreeningOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    bmi: float
    created_at: datetime
    predictions: list[PredictionOut]
    disclaimer: str = "This is a screening result, not a diagnosis. If any risk is high, please see a doctor."


class FollowUpIn(BaseModel):
    status: Literal["open", "contacted", "closed"]
    note: str = Field(default="", max_length=2000)


class ActivateIn(BaseModel):
    model_id: int


class RoleIn(BaseModel):
    role: Literal["person", "staff", "admin"]
