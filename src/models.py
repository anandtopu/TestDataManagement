from pydantic import BaseModel, Field, EmailStr
from typing import Optional

class Office(BaseModel):
    officeCode: int
    city: str
    phone: str
    addressLine1: str
    addressLine2: Optional[str]
    state: Optional[str]
    country: str
    postalCode: str
    territory: str

class Employee(BaseModel):
    employeeNumber: int
    lastName: str
    firstName: str
    extension: int
    email: EmailStr
    officeCode: int
    reportsTo: Optional[int]
    jobTitle: str

class ProductLine(BaseModel):
    productLine: str
    textDescription: str

class Product(BaseModel):
    productCode: int
    productName: str
    productLine: str
    productScale: int
    productVendor: str
    productDescription: str
    quantityInStock: int
    buyPrice: float
    MSRP: float

class Customer(BaseModel):
    customerNumber: int
    customerName: str
    contactLastName: str
    contactFirstName: str
    phone: str
    addressLine1: str
    addressLine2: Optional[str]
    city: str
    state: Optional[str]
    postalCode: str
    country: str
    salesRepEmployeeNumber: Optional[int]
    creditLimit: float

class Order(BaseModel):
    orderNumber: int
    orderDate: str
    requiredDate: str
    shippedDate: Optional[str]
    status: str
    comments: Optional[str]
    customerNumber: int

class OrderDetail(BaseModel):
    orderNumber: int
    productCode: int
    quantityOrdered: int
    priceEach: float
    orderLineNumber: int

class Payment(BaseModel):
    customerNumber: int
    checkNumber: int
    paymentDate: str
    amount: float