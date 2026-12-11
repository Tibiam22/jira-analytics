select
    organization,
    count(*) as tickets_created,
    count(*) filter (where status != 'resolved') as unresolved_tickets,
    count(*) filter (where status != 'resolved' and priority = 'high') as high_priority_backlog
from {{ ref('stg_issues') }}
group by organization
