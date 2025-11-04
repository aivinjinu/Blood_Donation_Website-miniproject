# In core/templatetags/custom_filters.py
from django import template

register = template.Library()

@register.filter
def get_item(dictionary, key):
    """Allows accessing a dictionary key with a variable in templates."""
    if isinstance(dictionary, dict):
        return dictionary.get(key)
    return None