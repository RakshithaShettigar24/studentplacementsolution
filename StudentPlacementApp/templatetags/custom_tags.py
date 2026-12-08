from django import template

register = template.Library()


@register.filter
def get_value(obj, attr):
    """
    Safely get attribute value from an object.
    Usage in template:
        {{ instance|get_value:"field_name" }}
    """
    return getattr(obj, attr, "")

@register.filter
def dict_get(dictionary, key):
    return dictionary.get(key)

@register.filter
def get_item(dictionary, key):
    """
    Allows dictionary access in templates:
    {{ mydict|get_item:key }}
    """
    if dictionary:
        return dictionary.get(key)
    return None