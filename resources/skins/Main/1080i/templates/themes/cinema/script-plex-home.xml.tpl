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
