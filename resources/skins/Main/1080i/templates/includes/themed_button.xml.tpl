<control type="button" id="{{ id }}">
    {% if visible %}<visible{% if allowhiddenfocus %} allowhiddenfocus="true"{% endif %}>{{ visible }}</visible>{% endif %}
    {% if name == "play" and theme.buttons.play_pill.show and attr.pill_y %}{% else %}<hitrect x="{{ hitrect.x|default(40) }}" y="{{ hitrect.y|default(40)|vscale }}" w="{{ hitrect.w|default(96) }}" h="{{ hitrect.h|default(60)|vscale }}" />{% endif %}
    {% if enable %}<enable>{{ enable }}</enable>{% endif %}
    {% if elements %}{% spaceless %} {# simple key/value elements #}
        {% for var, value in elements %}<{{ var }}>{{ value }}</{{ var }}>{% endfor %}{% endspaceless %}
    {% endif %}
    {% if name == "play" and theme.buttons.zoomPlayButton %}
        <animation effect="zoom" start="100" end="124" time="100" center="63,{{ vscale(50) }}" reversible="false" condition="Control.HasFocus({{ id }})">Conditional</animation>
        <animation effect="zoom" start="124" end="100" time="100" center="63,{{ vscale(50) }}" reversible="false" condition="!Control.HasFocus({{ id }})">Conditional</animation>
    {% endif %}
    {% for direction in ("onleft", "onright", "onup", "ondown") %}{% spaceless %}
        {% if resolve("direction") %}<{{ direction }}>{{ resolve("direction") }}</{{ direction }}>{% endif %}
    {% endspaceless %}{% endfor %}
    {% if name == "play" and theme.buttons.play_pill.show and attr.pill_y %}
    {# the Play button as a labelled pill, as wide as its label; the icon is part of the texture's left border.
       Only where the screen's button settings place it (pill_y): library headers keep the icon. #}
    <posx>{{ theme.buttons.play_pill.posx }}</posx>
    <posy>{{ attr.pill_y|default(0)|vscale }}</posy>
    <width min="{{ theme.buttons.play_pill.min }}" max="{{ theme.buttons.play_pill.max }}">auto</width>
    <height>{{ theme.buttons.play_pill.height|vscale }}</height>
    <font>{{ font|default("font12") }}</font>
    <align>left</align>
    <aligny>center</aligny>
    <textoffsetx>{{ theme.buttons.play_pill.text_offset }}</textoffsetx>
    <textcolor>{{ theme.buttons.play_pill.color }}</textcolor>
    <focusedcolor>{{ theme.buttons.play_pill.focus_color }}</focusedcolor>
    <texturefocus border="{{ theme.buttons.play_pill.border }}">{{ theme.buttons.play_pill.focus }}</texturefocus>
    <texturenofocus border="{{ theme.buttons.play_pill.border }}">{{ theme.buttons.play_pill.nofocus }}</texturenofocus>
    <label>{{ pill_label|default(theme.buttons.play_pill.label) }}</label>
    {% else %}
    <posx>{{ attr.posx|default(0) }}</posx>
    <posy>{{ attr.posy|default(0)|vscale }}</posy>
    <width>{{ attr.width }}</width>
    <height>{{ attr.height|vscale }}</height>
    <font>{{ font|default("font12") }}</font>
    <texturefocus{% if theme.buttons.useFocusColor %} colordiffuse="{{ theme.buttons.focusColor|default(theme.colors.focus) }}"{% endif %}>{{ theme.assets.buttons.base }}{{ name }}{{ theme.assets.buttons.focusSuffix }}.png</texturefocus>
    <texturenofocus{% if theme.buttons.useNoFocusColor %} colordiffuse="{{ theme.buttons.noFocusColor|default('99FFFFFF') }}"{% endif %}>{{ theme.assets.buttons.base }}{{ name }}.png</texturenofocus>
    <label> </label>
    {% endif %}
    {% if xml %}{% spaceless %} {# complex elements #}
        {% for element in xml %}
            <{{ element.type}}{% if element.attrs %} {% for name, value in attrs %}{{ name }}="{{ value }}"{% if not loop.is_last %} {% endif %}{% endfor %}{% endif %}>{{ element.value }}</{{ element.type }}>
        {% endfor %}
    {% endspaceless %}{% endif %}
</control>
{% if name == "play" and theme.buttons.play_pill.show and attr.pill_y %}
{# keeps the next button's icon as far from the pill as icons are from each other. It needs an id of its own:
   a group list chains left/right through its children by id, and Kodi stops at a child without one. #}
<control type="label" id="{{ id }}90">
    {% if visible %}<visible>{{ visible }}</visible>{% endif %}
    <width>{{ theme.buttons.play_pill.gap_after }}</width>
    <height>1</height>
    <label> </label>
</control>
{% endif %}