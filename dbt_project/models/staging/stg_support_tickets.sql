select t.ticket_id, t.order_id, t.language, l.category, l.model_id, l.taxonomy_version
from {{ source('raw', 'tickets') }} t
left join {{ source('raw', 'ticket_labels') }} l on t.ticket_id = l.ticket_id
