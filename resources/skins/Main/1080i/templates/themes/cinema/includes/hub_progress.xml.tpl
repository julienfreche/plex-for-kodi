{# Cinema: a thin bar floating inside the rounded artwork instead of a full-width strip on its bottom edge #}
{% with top = y - 18 %}
<control type="group">
    <visible>!String.IsEmpty(ListItem.Property(progress))</visible>
    <posx>14</posx>
    <posy>{{ vscale(top) }}</posy>
    <control type="image">
        <posx>0</posx>
        <posy>0</posy>
        <width>{{ w - 28 }}</width>
        <height>{{ vscale(6) }}</height>
        <texture>script.plex/white-square.png</texture>
        <colordiffuse>99000000</colordiffuse>
    </control>
    <control type="image">
        <posx>0</posx>
        <posy>0</posy>
        <width>{{ w - 28 }}</width>
        <height>{{ vscale(6) }}</height>
        <texture>$INFO[ListItem.Property(progress)]</texture>
        <colordiffuse>FFFFFFFF</colordiffuse>
    </control>
</control>
{% endwith %}
