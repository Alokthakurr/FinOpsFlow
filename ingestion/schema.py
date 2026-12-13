"""
Schema definitions for raw AWS CUR and Azure Billing CSV ingestion.
"""

AWS_CUR_REQUIRED_COLUMNS = [
    "lineItem/UsageStartDate",
    "lineItem/ProductCode",
    "product/instanceType",
    "lineItem/UsageAccountId",
    "lineItem/UsageAmount",
    "lineItem/UnblendedCost",
]

AZURE_BILLING_REQUIRED_COLUMNS = [
    "UsageDateTime",
    "ServiceName",
    "ArmSkuName",
    "SubscriptionId",
    "Quantity",
    "CostInBillingCurrency",
]

AWS_DTYPE_MAP = {
    "lineItem/ProductCode": "string",
    "product/instanceType": "string",
    "lineItem/UsageAccountId": "string",
    "lineItem/UsageAmount": "float64",
    "lineItem/UnblendedCost": "float64",
}

AZURE_DTYPE_MAP = {
    "ServiceName": "string",
    "ArmSkuName": "string",
    "SubscriptionId": "string",
    "Quantity": "float64",
    "CostInBillingCurrency": "float64",
}