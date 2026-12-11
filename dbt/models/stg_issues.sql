select
    payload ->> '$.key' as issue_key,
    payload ->> '$.fields.organization' as organization,
    lower(payload ->> '$.fields.status.name') as status,
    lower(payload ->> '$.fields.priority.name') as priority,
    cast(left(payload ->> '$.fields.created', 10) as date) as created_date
from {{ source('raw', 'issues') }}
