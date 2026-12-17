select
    status,
    count(*) as orders,
    round(100.0 * count(*) / sum(count(*)) over (), 1) as pct
from {{ ref('fct_orders') }}
group by status
order by orders desc