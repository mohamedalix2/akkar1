from django import template

register = template.Library()

@register.filter
def riyal(value):
    if value is None:
        return ''
    return f'{value:,} <span class="sar-symbol">﷼</span>'
