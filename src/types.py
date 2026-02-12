from pydantic import BaseModel,Field
from typing import List, Dict, Any, Optional

class ListItems(BaseModel):
    title: str = Field(..., description="Title for the list of items")
    items: List[str] = Field(..., description="List of items")


class TableItem(BaseModel):
    title: str = Field(..., description="Title for the table")
    headers: List[str] = Field(..., description="List of column headers for the table")
    rows: List[List[str]] = Field(..., description="List of rows for the table, where each row is a list of cell values corresponding to the headers")
11

class RecommendationInput(BaseModel):
    members: Optional[Dict[str, int]] = Field(None, description="Member relationships and ages, e.g. {'self': 30, 'spouse': 28, 'son1': 5}. Supported: self, spouse, mother, father, son, daughter (with optional numbers).")
    sum_insured: Optional[int] = Field(None, description="Coverage amount in INR, e.g. 500000, 1000000.")
    pincode: Optional[str] = Field(None, description="6-digit Indian pincode for location-based filtering.")
    follow_up_question: Optional[str] = Field(None, description="If any required field is still missing, a specific question to ask the user to gather it.")


class Recommedation(BaseModel):
    quick_analysis: ListItems= Field(...,description="A quick analysis of the produts being compared, short and precise")
    features_table: TableItem= Field(...,description="A table comparing the features of the products being compared, with product names as headers and features as rows")
    considerations:List[ListItems]=Field(..., description="A list of consideration on why you should choose this product over the others.")
    Conclusion: str=Field(..., description="A final recommendation on which product to choose based on the analysis and comparison")
