{% extends "templates/script-plex-home.xml.tpl" %}
{# Cinema: the section bar is a centred row of text pills instead of icon tiles #}

{% block section_list_position %}
            <posx>-145</posx>
            <posy>0</posy>
            <width>2430</width>
            <height>{{ vscale(240) }}</height>
{% endblock section_list_position %}

{% block section_layouts %}
            {# the list keeps the focus and the selection, the pills themselves are drawn by the section bar below #}
            <itemlayout width="230"></itemlayout>
            <focusedlayout width="230"></focusedlayout>
{% endblock section_layouts %}

{# hub titles in sentence case and a size up #}
{% block hub_title %}
        <control type="label">
            <posx>60</posx>
            <posy>0</posy>
            <width>1000</width>
            <height>{{ vscale(87) }}</height>
            <font>font13</font>
            <align>left</align>
            <aligny>center</aligny>
            <textcolor>FFFFFFFF</textcolor>
            <label>[B]$INFO[Window.Property(hub.{{ hub_id }})][/B]</label>
        </control>
{% endblock hub_title %}


{# Hero: the focused hub item is described in the upper half of the screen, its hub sits below.
   Everything above the focused hub fades out to make room.
   "A hub has the focus" is the add-on's off.sections property, not hub.focus: that one keeps its
   last value when the focus moves back up to the section bar. #}
{% block hub_list_animations %}
    <animation type="Conditional" condition="!String.IsEmpty(Window(10000).Property(script.plex.off.sections))" reversible="true">
        <effect type="slide" end="0,{{ vscale(320) }}" time="200" tween="sine" easing="inout"/>
    </animation>
    {# hubs after the first normally leave part of the previous hub in view; here they all sit at the same height #}
    <animation type="Conditional" condition="Integer.IsGreater(Window.Property(hub.focus),0)" reversible="true">
        <effect type="slide" end="0,{{ vscale(-210) }}" time="200" tween="sine" easing="inout"/>
    </animation>
{% endblock hub_list_animations %}

{% block hub_group_animations %}
        {# start is required: a conditional fade defaults to start="0", which leaves the row hidden once reversed #}
        <animation effect="fade" start="100" end="0" time="150" condition="Integer.IsGreater(Window.Property(hub.focus),{{ i }})">Conditional</animation>
{% endblock hub_group_animations %}

{% block background %}
{{ super() }}
{# Section bar: one pill per section, sized to its label and centred as a row. It mirrors the section
   list (101) and stays on screen, moving up into the header's place while a hub has the focus. #}
<control type="grouplist">
    <animation effect="slide" end="0,{{ vscale(-96) }}" time="200" tween="sine" easing="inout" condition="!String.IsEmpty(Window(10000).Property(script.plex.off.sections)) + !ControlGroup(200).HasFocus(0)">Conditional</animation>
    <posx>60</posx>
    <posy>{{ vscale(136) }}</posy>
    <width>1800</width>
    <height>{{ vscale(64) }}</height>
    <orientation>horizontal</orientation>
    <align>center</align>
    <itemgap>8</itemgap>
    {# more sections than this are not drawn; the row does not scroll #}
    {% for i in range(12) %}
    <!-- other section -->
    <control type="button">
        <visible>!String.IsEmpty(Container(101).ListItemAbsolute({{ i }}).Property(item)) + !Integer.IsEqual(Container(101).CurrentItem,{{ i + 1 }})</visible>
        <width min="96" max="420">auto</width>
        <height>{{ vscale(64) }}</height>
        <font>font12</font>
        <align>center</align>
        <aligny>center</aligny>
        <textoffsetx>30</textoffsetx>
        <textcolor>B3FFFFFF</textcolor>
        <texturenofocus>-</texturenofocus>
        <texturefocus>-</texturefocus>
        <label>$INFO[Container(101).ListItemAbsolute({{ i }}).Label]</label>
    </control>
    <!-- selected section while the focus is elsewhere -->
    <control type="button">
        <visible>!String.IsEmpty(Container(101).ListItemAbsolute({{ i }}).Property(item)) + Integer.IsEqual(Container(101).CurrentItem,{{ i + 1 }}) + !Control.HasFocus(101)</visible>
        <width min="96" max="420">auto</width>
        <height>{{ vscale(64) }}</height>
        <font>font12</font>
        <align>center</align>
        <aligny>center</aligny>
        <textoffsetx>30</textoffsetx>
        <textcolor>FFFFFFFF</textcolor>
        <texturenofocus border="31" colordiffuse="33FFFFFF">script.plex/cinema/pill.png</texturenofocus>
        <texturefocus>-</texturefocus>
        <label>$INFO[Container(101).ListItemAbsolute({{ i }}).Label]</label>
    </control>
    <!-- focused section -->
    <control type="button">
        <visible>!String.IsEmpty(Container(101).ListItemAbsolute({{ i }}).Property(item)) + Integer.IsEqual(Container(101).CurrentItem,{{ i + 1 }}) + Control.HasFocus(101)</visible>
        <width min="96" max="420">auto</width>
        <height>{{ vscale(64) }}</height>
        <font>font12</font>
        <align>center</align>
        <aligny>center</aligny>
        <textoffsetx>30</textoffsetx>
        <textcolor>FF1F1F1F</textcolor>
        <texturenofocus border="31" colordiffuse="FFFFFFFF">script.plex/cinema/pill.png</texturenofocus>
        <texturefocus>-</texturefocus>
        <label>$INFO[Container(101).ListItemAbsolute({{ i }}).Label]</label>
    </control>
    {% endfor %}
</control>
<control type="group">
    <visible>!String.IsEmpty(Window(10000).Property(script.plex.off.sections))</visible>
    <animation effect="fade" start="0" end="100" time="200">Visible</animation>
    <animation effect="fade" start="100" end="0" time="150">Hidden</animation>
    <control type="image">
        <posx>0</posx>
        <posy>0</posy>
        <width>1400</width>
        <height>1080</height>
        <texture>script.plex/cinema/fade-left.png</texture>
        <colordiffuse>D9000000</colordiffuse>
    </control>
    <control type="image">
        <posx>0</posx>
        <posy>{{ vscale(430) }}</posy>
        <width>1920</width>
        <height>{{ vscale(650) }}</height>
        <texture>script.plex/cinema/fade-bottom.png</texture>
        <colordiffuse>E6000000</colordiffuse>
    </control>
    <control type="label">
        <visible>String.IsEmpty(Window.Property(focused.logo))</visible>
        <posx>60</posx>
        <posy>{{ vscale(150) }}</posy>
        <width>1100</width>
        <height>{{ vscale(80) }}</height>
        <font>font52_title</font>
        <align>left</align>
        <aligny>center</aligny>
        <textcolor>FFFFFFFF</textcolor>
        <label>$INFO[Window.Property(focused.title)]</label>
    </control>
    <control type="image">
        <visible>!String.IsEmpty(Window.Property(focused.logo))</visible>
        <posx>60</posx>
        <posy>{{ vscale(112) }}</posy>
        <width>600</width>
        <height>{{ vscale(118) }}</height>
        <aspectratio align="left" aligny="bottom">keep</aspectratio>
        <fadetime>150</fadetime>
        <texture background="true">$INFO[Window.Property(focused.logo)]</texture>
    </control>
    <control type="label">
        <posx>60</posx>
        <posy>{{ vscale(240) }}</posy>
        <width>1100</width>
        <height>{{ vscale(40) }}</height>
        <font>font13</font>
        <align>left</align>
        <aligny>center</aligny>
        <textcolor>FFFFFFFF</textcolor>
        <label>$INFO[Window.Property(focused.subtitle),, [COLOR B3FFFFFF]&#8226;[/COLOR] ]$INFO[Window.Property(focused.meta)]</label>
    </control>
    <control type="textbox">
        <posx>60</posx>
        <posy>{{ vscale(300) }}</posy>
        <width>960</width>
        <height>{{ vscale(110) }}</height>
        <font>font12</font>
        <align>left</align>
        <textcolor>CCFFFFFF</textcolor>
        <label>$INFO[Window.Property(focused.summary)]</label>
    </control>
</control>
{% endblock background %}
