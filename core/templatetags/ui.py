from django import template
from django.utils.html import format_html
from django.utils.safestring import mark_safe

register = template.Library()

# Однакові векторні іконки замість емодзі (емодзі виглядають по-різному в Windows/iOS/Android).
_ICONS = {
    "📐": '<path d="M4 20V4l16 16z"/><path d="M4 9h3M4 14h5"/>',
    "🏭": '<path d="M3 21V11l6 4v-4l6 4V5h4v16z"/><path d="M7 18h2M12 18h2M16 18h1"/>',
    "⚡": '<path d="M13 2 4 14h7l-1 8 9-12h-7z"/>',
    "🤝": '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/>',
    "🧾": '<path d="M6 3h12v18l-3-2-3 2-3-2-3 2z"/><path d="M9 8h6M9 12h6"/>',
    "◆": '<path d="M12 3l8 9-8 9-8-9z"/>',
}


@register.filter
def icon(value):
    """Показує SVG-іконку для знайомого емодзі, інакше — звичайний текст."""
    key = (value or "◆").strip()
    body = _ICONS.get(key)
    if not body:
        return format_html("{}", key)
    return mark_safe(
        '<svg class="ico" viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" '
        'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">'
        + body + "</svg>"
    )
