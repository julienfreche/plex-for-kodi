{% extends "templates/script-plex-home.xml.tpl" %}
{# Cinema: the section bar is a row of text pills instead of icon tiles #}

{% block section_list_position %}
            <posx>-145</posx>
            <posy>0</posy>
            <width>2430</width>
            <height>{{ vscale(240) }}</height>
{% endblock section_list_position %}

{% block section_layouts %}
            <itemlayout width="230">
                <control type="group">
                    <visible>!String.IsEmpty(ListItem.Property(item))</visible>
                    <posx>10</posx>
                    <posy>{{ vscale(40) }}</posy>
                    <control type="label">
                        <scroll>false</scroll>
                        <posx>0</posx>
                        <posy>0</posy>
                        <width>210</width>
                        <height>{{ vscale(64) }}</height>
                        <font>font12</font>
                        <align>center</align>
                        <aligny>center</aligny>
                        <textcolor>B3FFFFFF</textcolor>
                        <label>$INFO[ListItem.Label]</label>
                    </control>
                </control>
            </itemlayout>

            <focusedlayout width="230">
                <control type="group">
                    <visible>!String.IsEmpty(ListItem.Property(item))</visible>
                    <posx>10</posx>
                    <posy>{{ vscale(40) }}</posy>
                    <!-- selected section while the focus is elsewhere -->
                    <control type="image">
                        <visible>!Control.HasFocus(101)</visible>
                        <posx>0</posx>
                        <posy>0</posy>
                        <width>210</width>
                        <height>{{ vscale(64) }}</height>
                        <texture border="31">script.plex/cinema/pill.png</texture>
                        <colordiffuse>33FFFFFF</colordiffuse>
                    </control>
                    <!-- focused section -->
                    <control type="image">
                        <visible>Control.HasFocus(101)</visible>
                        <animation effect="fade" start="0" end="100" time="150">Visible</animation>
                        <posx>0</posx>
                        <posy>0</posy>
                        <width>210</width>
                        <height>{{ vscale(64) }}</height>
                        <texture border="31">script.plex/cinema/pill.png</texture>
                        <colordiffuse>FFFFFFFF</colordiffuse>
                    </control>
                    <control type="label">
                        <visible>!Control.HasFocus(101)</visible>
                        <scroll>false</scroll>
                        <posx>0</posx>
                        <posy>0</posy>
                        <width>210</width>
                        <height>{{ vscale(64) }}</height>
                        <font>font12</font>
                        <align>center</align>
                        <aligny>center</aligny>
                        <textcolor>FFFFFFFF</textcolor>
                        <label>$INFO[ListItem.Label]</label>
                    </control>
                    <control type="label">
                        <visible>Control.HasFocus(101)</visible>
                        <scroll>true</scroll>
                        <posx>12</posx>
                        <posy>0</posy>
                        <width>186</width>
                        <height>{{ vscale(64) }}</height>
                        <font>font12</font>
                        <align>center</align>
                        <aligny>center</aligny>
                        <textcolor>FF1F1F1F</textcolor>
                        <label>$INFO[ListItem.Label]</label>
                    </control>
                </control>
            </focusedlayout>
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
   Everything above the focused hub fades out to make room. #}
{% block hub_list_animations %}
    <animation type="Conditional" condition="!String.IsEmpty(Window.Property(hub.focus))" reversible="true">
        <effect type="slide" end="0,{{ vscale(320) }}" time="200" tween="sine" easing="inout"/>
    </animation>
    {# hubs after the first normally leave part of the previous hub in view; here they all sit at the same height #}
    <animation type="Conditional" condition="Integer.IsGreater(Window.Property(hub.focus),0)" reversible="true">
        <effect type="slide" end="0,{{ vscale(-210) }}" time="200" tween="sine" easing="inout"/>
    </animation>
{% endblock hub_list_animations %}

{% block section_group_animations %}
        <animation effect="fade" end="0" time="150" condition="!String.IsEmpty(Window.Property(hub.focus))">Conditional</animation>
{% endblock section_group_animations %}

{% block hub_group_animations %}
        <animation effect="fade" end="0" time="150" condition="Integer.IsGreater(Window.Property(hub.focus),{{ i }})">Conditional</animation>
{% endblock hub_group_animations %}

{% block background %}
{{ super() }}
<control type="group">
    <visible>!String.IsEmpty(Window.Property(hub.focus))</visible>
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
