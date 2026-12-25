select zone_id, plz, bezirk, ortsteil, station_id from {{ source('raw', 'zones') }}
