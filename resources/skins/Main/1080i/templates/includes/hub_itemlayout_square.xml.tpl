<!-- Square item layout (244x244) - uses hub_id variable -->
<itemlayout width="287" condition="String.IsEqual(Window.Property(hub.display.{{ hub_id }}),square)">
    <control type="group">
        <posx>55</posx>
        <posy>{{ vscale(72) }}</posy>
        <control type="group">
            <posx>5</posx>
            <posy>5</posy>
            <control type="group">
                <visible>!String.IsEmpty(ListItem.Property(is.end))</visible>
                <control type="image">
                    <posx>0</posx>
                    <posy>0</posy>
                    <width>244</width>
                    <height>{{ vscale(244) }}</height>
                    <texture colordiffuse="FF404040">script.plex/white-square.png</texture>
                </control>
                <control type="image">
                    <visible>String.IsEmpty(ListItem.Property(is.updating))</visible>
                    <posx>91.5</posx>
                    <posy>{{ vscale(72) }}</posy>
                    <width>61</width>
                    <height>{{ vscale(100) }}</height>
                    <texture colordiffuse="40000000">script.plex/indicators/chevron-white.png</texture>
                </control>
                <control type="image">
                    <visible>!String.IsEmpty(ListItem.Property(is.updating))</visible>
                    <posx>58</posx>
                    <posy>{{ vscale(58) }}</posy>
                    <width>128</width>
                    <height>{{ vscale(128) }}</height>
                    <texture>script.plex/home/busy.gif</texture>
                </control>
            </control>
            {% if theme.hubs.placeholder %}
            {# opaque card under the artwork, in a plus shape: the artwork's rounded rectangle without its corners #}
            <control type="image">
                <posx>14</posx>
                <posy>{{ vscale(0) }}</posy>
                <width>216</width>
                <height>{{ vscale(244) }}</height>
                <texture>{{ theme.hubs.placeholder }}</texture>
            </control>
            <control type="image">
                <posx>0</posx>
                <posy>{{ vscale(14) }}</posy>
                <width>244</width>
                <height>{{ vscale(216) }}</height>
                <texture>{{ theme.hubs.placeholder }}</texture>
            </control>
            {% else %}
            <control type="image">
                <posx>0</posx>
                <posy>0</posy>
                <width>244</width>
                <height>{{ vscale(244) }}</height>
                <texture{% if theme.hubs.masks.square %} diffuse="{{ theme.hubs.masks.square }}"{% endif %}>$INFO[ListItem.Property(thumb.fallback)]</texture>
            </control>
            {% endif %}
            <control type="image">
                <posx>0</posx>
                <posy>0</posy>
                <width>244</width>
                <height>{{ vscale(244) }}</height>
                <texture background="true"{% if theme.hubs.masks.square %} diffuse="{{ theme.hubs.masks.square }}"{% endif %}>$INFO[ListItem.Thumb]</texture>
                <aspectratio{% if theme.hubs.masks.square %} scalediffuse="false"{% endif %}>scale</aspectratio>
            </control>
            {% include "includes/hub_progress.xml.tpl" with w=244 & y=234 %}
            <control type="label">
                <scroll>false</scroll>
                <posx>0</posx>
                <posy>{{ vscale(254) }}</posy>
                <width>244</width>
                <height>{{ vscale(35) }}</height>
                <font>font10</font>
                <align>center</align>
                <textcolor>FFFFFFFF</textcolor>
                <label>$INFO[ListItem.Label]</label>
            </control>
            <control type="label">
                <scroll>false</scroll>
                <visible>!String.IsEmpty(Window.Property(hub.text2lines.{{ hub_id }}))</visible>
                <posx>0</posx>
                <posy>{{ vscale(281) }}</posy>
                <width>244</width>
                <height>{{ vscale(35) }}</height>
                <font>font10</font>
                <align>center</align>
                <textcolor>FFFFFFFF</textcolor>
                <label>$INFO[ListItem.Label2]</label>
            </control>
        </control>
    </control>
</itemlayout>
