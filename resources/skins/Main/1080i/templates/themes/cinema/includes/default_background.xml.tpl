{% include "templates/includes/default_background.xml.tpl" %}
{# Cinema: every screen gets the same scrim over its backdrop, darker towards the left and the bottom where the text sits #}
<control type="image">
    <posx>0</posx>
    <posy>0</posy>
    <width>1400</width>
    <height>1080</height>
    <texture>script.plex/cinema/fade-left.png</texture>
    <colordiffuse>99000000</colordiffuse>
</control>
<control type="image">
    <posx>0</posx>
    <posy>{{ vscale(430) }}</posy>
    <width>1920</width>
    <height>{{ vscale(650) }}</height>
    <texture>script.plex/cinema/fade-bottom.png</texture>
    <colordiffuse>99000000</colordiffuse>
</control>
