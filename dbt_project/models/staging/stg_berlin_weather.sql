select station_id, hour_utc, rain_mm, provenance from {{ source('raw', 'weather') }}
