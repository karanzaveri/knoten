{% macro late_minutes(promised, delivered) %}
    {% if target.type == 'bigquery' %}
        greatest(0, cast(ceil(timestamp_diff({{ delivered }}, {{ promised }}, microsecond) / 60000000.0) as int64))
    {% else %}
        greatest(0, cast(ceil(date_diff('microsecond', {{ promised }}, {{ delivered }}) / 60000000.0) as bigint))
    {% endif %}
{% endmacro %}
