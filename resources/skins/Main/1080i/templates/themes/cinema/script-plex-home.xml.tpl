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
        {# rows fade in when a library's hubs are (re)drawn instead of popping in #}
        <animation effect="fade" start="0" end="100" time="220">Visible</animation>
        {# start is required: a conditional fade defaults to start="0", which leaves the row hidden once reversed #}
        <animation effect="fade" start="100" end="0" time="150" condition="Integer.IsGreater(Window.Property(hub.focus),{{ i }})">Conditional</animation>
{% endblock hub_group_animations %}

{% block background %}
{{ super() }}
{# Section bar: one label per section, centred as a row, with a pill marking the selected one. It mirrors
   the section list (101) and stays on screen, moving up into the header's place while a hub has the focus. #}
<control type="group">
    <animation effect="slide" end="0,{{ vscale(-96) }}" time="200" tween="sine" easing="inout" condition="!String.IsEmpty(Window(10000).Property(script.plex.off.sections)) + !ControlGroup(200).HasFocus(0)">Conditional</animation>
    {# the search screen is drawn inside this window, above the backdrop: the bar must not show through #}
    <visible>String.IsEmpty(Window.Property(search.dialog))</visible>
    <posx>{{ theme.home.section_bar.x }}</posx>
    <posy>{{ vscale(136) }}</posy>
    <width>{{ theme.home.section_bar.width }}</width>
    <height>{{ vscale(64) }}</height>
    {# Everything in the row sits in one group, which Python slides when the row is wider than the bar, so
       the selected section stays in view. #}
    <control type="group" id="3680">
    {# The selection marker, drawn twice (lib/windows/sectionbar.py gives each part one conditional animation
       per section). Away from the bar: translucent, two round caps and a stretched middle, which jumps to
       the selected section. On the bar: opaque, two caps and overlapping flat pieces that only slide, which glides. When the
       focus moves onto or off the bar the two swap at once (see below) and the labels cross-fade over them. #}
    <control type="group">
        <visible>!String.IsEmpty(Container(101).ListItem.Property(item)) + !Integer.IsGreater(Container(101).CurrentItem,{{ theme.home.section_bar.max_sections }}) + !String.IsEmpty(Window.Property(section.bar.ready))</visible>
        {% with cap = theme.home.section_bar.cap & body = theme.home.section_bar.body & narrowest = theme.home.section_bar.min %}
        {# Both markers stay visible and are only faded out: Kodi does not run the animations inside a hidden
           group, so a hidden marker would stay on the section it last showed and slide across the bar when shown
           again. The swap is instant (time 0): Kodi fades each image on its own, and the opaque marker's flat
           pieces overlap, so mid-fade its middle was a bright square between two grey caps. #}
        <control type="group">
            <animation effect="fade" start="100" end="0" time="0" condition="Control.HasFocus(101)" reversible="true">Conditional</animation>
            <control type="group" id="3681">
                <control type="image">
                    <width>{{ cap }}</width>
                    <height>{{ vscale(64) }}</height>
                    <texture colordiffuse="33FFFFFF">script.plex/cinema/pill-left.png</texture>
                </control>
            </control>
            <control type="group" id="3682">
                <posx>{{ cap }}</posx>
                <control type="image" id="3683">
                    <width>{{ body }}</width>
                    <height>{{ vscale(64) }}</height>
                    <texture colordiffuse="33FFFFFF">script.plex/white-square.png</texture>
                </control>
            </control>
            <control type="group" id="3685">
                <posx>{{ cap + body }}</posx>
                <control type="image">
                    <width>{{ cap }}</width>
                    <height>{{ vscale(64) }}</height>
                    <texture colordiffuse="33FFFFFF">script.plex/cinema/pill-right.png</texture>
                </control>
            </control>
        </control>
        <control type="group">
            <animation effect="fade" start="100" end="0" time="0" condition="!Control.HasFocus(101)" reversible="true">Conditional</animation>
            {# the flat pieces first, the caps over them #}
            {% for k in range(theme.home.section_bar.pieces) %}
            <control type="group" id="{{ k + 3688 }}">
                <posx>{{ cap }}</posx>
                <control type="image">
                    <width>{{ narrowest - cap - cap }}</width>
                    <height>{{ vscale(64) }}</height>
                    <texture>script.plex/white-square.png</texture>
                </control>
            </control>
            {% endfor %}
            <control type="group" id="3686">
                <control type="image">
                    <width>{{ cap }}</width>
                    <height>{{ vscale(64) }}</height>
                    <texture>script.plex/cinema/pill-left.png</texture>
                </control>
            </control>
            <control type="group" id="3687">
                <control type="image">
                    <width>{{ cap }}</width>
                    <height>{{ vscale(64) }}</height>
                    <texture>script.plex/cinema/pill-right.png</texture>
                </control>
            </control>
        </control>
        {% endwith %}
    </control>
    {# One label per section in three states; Python sets each one's position and width. The theme's
       max_sections of them are drawn; a row wider than the bar slides with the selection. #}
    {% for i in range(theme.home.section_bar.max_sections) %}
    <!-- measures the label: sized by Kodi, read by Python, never seen -->
    <control type="button" id="{{ i + 3790 }}">
        <visible>!String.IsEmpty(Container(101).ListItemAbsolute({{ i }}).Property(item))</visible>
        <posy>-400</posy>
        <width min="{{ theme.home.section_bar.min }}" max="{{ theme.home.section_bar.max }}">auto</width>
        <height>{{ vscale(64) }}</height>
        <font>font12</font>
        <textoffsetx>{{ theme.home.section_bar.padding }}</textoffsetx>
        <textcolor>00FFFFFF</textcolor>
        <texturenofocus>-</texturenofocus>
        <texturefocus>-</texturefocus>
        <label>$INFO[Container(101).ListItemAbsolute({{ i }}).Label]</label>
    </control>
    <!-- other section -->
    <control type="button" id="{{ i + 3700 }}">
        <visible>!String.IsEmpty(Container(101).ListItemAbsolute({{ i }}).Property(item)) + !Integer.IsEqual(Container(101).CurrentItem,{{ i + 1 }}) + !String.IsEmpty(Window.Property(section.bar.ready))</visible>
        <animation effect="fade" start="0" end="100" time="200" reversible="true">VisibleChange</animation>
        <width>96</width>
        <height>{{ vscale(64) }}</height>
        <font>font12</font>
        <align>center</align>
        <aligny>center</aligny>
        <textcolor>B3FFFFFF</textcolor>
        <texturenofocus>-</texturenofocus>
        <texturefocus>-</texturefocus>
        <label>$INFO[Container(101).ListItemAbsolute({{ i }}).Label]</label>
    </control>
    <!-- selected section while the focus is elsewhere -->
    <control type="button" id="{{ i + 3730 }}">
        <visible>!String.IsEmpty(Container(101).ListItemAbsolute({{ i }}).Property(item)) + Integer.IsEqual(Container(101).CurrentItem,{{ i + 1 }}) + !Control.HasFocus(101) + !String.IsEmpty(Window.Property(section.bar.ready))</visible>
        <animation effect="fade" start="0" end="100" time="200" reversible="true">VisibleChange</animation>
        <width>96</width>
        <height>{{ vscale(64) }}</height>
        <font>font12</font>
        <align>center</align>
        <aligny>center</aligny>
        <textcolor>FFFFFFFF</textcolor>
        <texturenofocus>-</texturenofocus>
        <texturefocus>-</texturefocus>
        <label>$INFO[Container(101).ListItemAbsolute({{ i }}).Label]</label>
    </control>
    <!-- focused section -->
    <control type="button" id="{{ i + 3760 }}">
        <visible>!String.IsEmpty(Container(101).ListItemAbsolute({{ i }}).Property(item)) + Integer.IsEqual(Container(101).CurrentItem,{{ i + 1 }}) + Control.HasFocus(101) + !String.IsEmpty(Window.Property(section.bar.ready))</visible>
        <animation effect="fade" start="0" end="100" time="200" reversible="true">VisibleChange</animation>
        <width>96</width>
        <height>{{ vscale(64) }}</height>
        <font>font12</font>
        <align>center</align>
        <aligny>center</aligny>
        <textcolor>FF1F1F1F</textcolor>
        <texturenofocus>-</texturenofocus>
        <texturefocus>-</texturefocus>
        <label>$INFO[Container(101).ListItemAbsolute({{ i }}).Label]</label>
    </control>
    {% endfor %}
    </control>
</control>
<control type="group">
    <visible>!String.IsEmpty(Window(10000).Property(script.plex.off.sections)) + String.IsEmpty(Window.Property(search.dialog))</visible>
    <animation effect="fade" start="0" end="100" time="200">Visible</animation>
    <animation effect="fade" start="100" end="0" time="150">Hidden</animation>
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
