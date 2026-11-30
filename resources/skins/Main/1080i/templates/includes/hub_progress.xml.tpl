{# Progress bar of a hub item: w is the artwork's width, y the bar's top (10 above the artwork's bottom edge) #}
<control type="group">
    <visible>!String.IsEmpty(ListItem.Property(progress))</visible>
    <posx>0</posx>
    <posy>{{ vscale(y) }}</posy>
    <control type="image">
        <posx>0</posx>
        <posy>0</posy>
        <width>{{ w }}</width>
        <height>{{ vscale(10) }}</height>
        <texture>script.plex/white-square.png</texture>
        <colordiffuse>C0000000</colordiffuse>
    </control>
    <control type="image">
        <posx>0</posx>
        <posy>1</posy>
        <width>{{ w }}</width>
        <height>{{ vscale(8) }}</height>
        <texture>$INFO[ListItem.Property(progress)]</texture>
        <colordiffuse>{{ theme.colors.selected }}</colordiffuse>
    </control>
</control>
