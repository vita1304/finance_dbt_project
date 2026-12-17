select
    customer_id,
    number_of_orders,
    total_lifetime_value
from {{ ref("dim_customers") }}
order by total_lifetime_value desc