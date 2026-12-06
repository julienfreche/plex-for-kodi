<!-- Poster focused layout (244x361) - uses hub_id variable -->
<focusedlayout width="287" condition="String.IsEqual(Window.Property(hub.display.{{ hub_id }}),poster)">
    <control type="group">
        <posx>55</posx>
        <posy>{{ vscale(72) }}</posy>
        <control type="group">
            <animation effect="zoom" start="100" end="110" time="100" center="127,{{ vscale(180.5) }}" reversible="false">Focus</animation>
            <animation effect="zoom" start="110" end="100" time="100" center="127,{{ vscale(180.5) }}" reversible="false">UnFocus</animation>
            <posx>0</posx>
            <posy>0</posy>
            <control type="image">
                <visible>Control.HasFocus({{ hub_id }})</visible>
                <posx>-40</posx>
                <posy>{{ vscale(-40) }}</posy>
                <width>334</width>
                <height>{{ vscale(451) }}</height>
                <texture border="42">script.plex/drop-shadow.png</texture>
            </control>
            <control type="group">
                <posx>5</posx>
                <posy>5</posy>
                <control type="group">
                    <visible>!String.IsEmpty(ListItem.Property(is.end))</visible>
                    <control type="image">
                        <posx>0</posx>
                        <posy>0</posy>
                        <width>244</width>
                        <height>{{ vscale(361) }}</height>
                        <texture colordiffuse="FF404040">script.plex/white-square.png</texture>
                    </control>
                    <control type="image">
                        <visible>String.IsEmpty(ListItem.Property(is.updating))</visible>
                        <posx>91.5</posx>
                        <posy>{{ vscale(130.5) }}</posy>
                        <width>61</width>
                        <height>{{ vscale(100) }}</height>
                        <texture colordiffuse="40000000">script.plex/indicators/chevron-white.png</texture>
                    </control>
                    <control type="image">
                        <visible>!String.IsEmpty(ListItem.Property(is.updating))</visible>
                        <posx>58</posx>
                        <posy>{{ vscale(116.5) }}</posy>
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
                    <height>{{ vscale(361) }}</height>
                    <texture>{{ theme.hubs.placeholder }}</texture>
                </control>
                <control type="image">
                    <posx>0</posx>
                    <posy>{{ vscale(14) }}</posy>
                    <width>244</width>
                    <height>{{ vscale(333) }}</height>
                    <texture>{{ theme.hubs.placeholder }}</texture>
                </control>
                {% else %}
                <control type="image">
                    <posx>0</posx>
                    <posy>0</posy>
                    <width>244</width>
                    <height>{{ vscale(361) }}</height>
                    <texture{% if theme.hubs.masks.poster %} diffuse="{{ theme.hubs.masks.poster }}"{% endif %}>$INFO[ListItem.Property(thumb.fallback)]</texture>
                </control>
                {% endif %}
                {# while a corner tab shows (includes/watched_indicator.xml.tpl), the artwork without its corner; otherwise whole #}
                <control type="image">
                    {% if 'poster'|tab_mask(theme.indicators.tab) %}<visible>{{ "ListItem"|tab_condition(indicators, True, False) }}</visible>{% endif %}
                    <posx>0</posx>
                    <posy>0</posy>
                    <width>244</width>
                    <height>{{ vscale(361) }}</height>
                    <texture background="true"{% if theme.hubs.masks.poster %} diffuse="{{ 'poster'|tab_mask(theme.indicators.tab) or theme.hubs.masks.poster }}"{% endif %}>$INFO[ListItem.Thumb]</texture>
                    <aspectratio{% if theme.hubs.masks.poster %} scalediffuse="false"{% endif %}>scale</aspectratio>
                </control>
                {% if 'poster'|tab_mask(theme.indicators.tab) %}
                <control type="image">
                    <visible>![{{ "ListItem"|tab_condition(indicators, True, False) }}]</visible>
                    <posx>0</posx>
                    <posy>0</posy>
                    <width>244</width>
                    <height>{{ vscale(361) }}</height>
                    <texture background="true"{% if theme.hubs.masks.poster %} diffuse="{{ theme.hubs.masks.poster }}"{% endif %}>$INFO[ListItem.Thumb]</texture>
                    <aspectratio{% if theme.hubs.masks.poster %} scalediffuse="false"{% endif %}>scale</aspectratio>
                </control>
                {% endif %}
                {% include "includes/hub_progress.xml.tpl" with w=244 & y=351 %}
                <control type="label">
                    <scroll>Control.HasFocus({{ hub_id }})</scroll>
                    <posx>0</posx>
                    <posy>{{ vscale(371) }}</posy>
                    <width>244</width>
                    <height>{{ vscale(35) }}</height>
                    <font>font10</font>
                    <align>center</align>
                    <textcolor>FFFFFFFF</textcolor>
                    <label>$INFO[ListItem.Label]</label>
                </control>
                <control type="label">
                    <scroll>Control.HasFocus({{ hub_id }})</scroll>
                    <visible>!String.IsEmpty(Window.Property(hub.text2lines.{{ hub_id }}))</visible>
                    <posx>0</posx>
                    <posy>{{ vscale(398) }}</posy>
                    <width>244</width>
                    <height>{{ vscale(35) }}</height>
                    <font>font10</font>
                    <align>center</align>
                    <textcolor>FFFFFFFF</textcolor>
                    <label>$INFO[ListItem.Label2]</label>
                </control>
                {% include "includes/watched_indicator.xml.tpl" with art=True & card_w=244 & xoff=244 & uw_size=48 & with_count=True & scale="medium" %}
            </control>
            <control type="image">
                <visible>Control.HasFocus({{ hub_id }})</visible>
                <posx>0</posx>
                <posy>0</posy>
                <width>254</width>
                <height>{{ vscale(371) }}</height>
                <texture border="{{ theme.hubs.focus_frame.border }}">{{ theme.hubs.focus_frame.texture }}</texture>
            </control>
        </control>
    </control>
</focusedlayout>
