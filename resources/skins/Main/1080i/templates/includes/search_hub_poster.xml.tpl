<itemlayout width="240" condition="String.IsEqual(Window.Property(hub.display.{{ hub_id }}),poster)">
    <control type="group">
        <posx>55</posx>
        <posy>{{ vscale(64) }}</posy>
        <control type="group">
            <posx>5</posx>
            <posy>5</posy>
            {% if theme.hubs.placeholder %}
            {# opaque card under the artwork, in a plus shape: the artwork's rounded rectangle without its corners #}
            <control type="image">
                <posx>11</posx>
                <posy>{{ vscale(0) }}</posy>
                <width>158</width>
                <height>{{ vscale(270) }}</height>
                <texture>{{ theme.hubs.placeholder }}</texture>
            </control>
            <control type="image">
                <posx>0</posx>
                <posy>{{ vscale(11) }}</posy>
                <width>180</width>
                <height>{{ vscale(248) }}</height>
                <texture>{{ theme.hubs.placeholder }}</texture>
            </control>
            {% else %}
            <control type="image">
                <posx>0</posx>
                <posy>0</posy>
                <width>180</width>
                <height>{{ vscale(270) }}</height>
                <texture{% if theme.hubs.masks.poster %} diffuse="{{ theme.hubs.masks.poster }}"{% endif %}>$INFO[ListItem.Property(thumb.fallback)]</texture>
                <aspectratio{% if theme.hubs.masks.poster %} scalediffuse="false"{% endif %}>scale</aspectratio>
            </control>
            {% endif %}
            <control type="image">
                <posx>0</posx>
                <posy>0</posy>
                <width>180</width>
                <height>{{ vscale(270) }}</height>
                <texture background="true"{% if theme.hubs.masks.poster %} diffuse="{{ theme.hubs.masks.poster }}"{% endif %}>$INFO[ListItem.Thumb]</texture>
                <aspectratio{% if theme.hubs.masks.poster %} scalediffuse="false"{% endif %}>scale</aspectratio>
            </control>
            <control type="label">
                <scroll>false</scroll>
                <posx>0</posx>
                <posy>{{ vscale(280) }}</posy>
                <width>180</width>
                <height>{{ vscale(35) }}</height>
                <font>font10</font>
                <align>center</align>
                <aligny>center</aligny>
                <textcolor>FFFFFFFF</textcolor>
                <label>$INFO[ListItem.Label]</label>
            </control>
        </control>
    </control>
</itemlayout>

<focusedlayout width="240" condition="String.IsEqual(Window.Property(hub.display.{{ hub_id }}),poster)">
    <control type="group">
        <posx>55</posx>
        <posy>{{ vscale(64) }}</posy>
        <control type="group">
            <animation effect="zoom" start="100" end="110" time="100" center="95,{{ vscale(140) }}" reversible="false">Focus</animation>
            <animation effect="zoom" start="110" end="100" time="100" center="95,{{ vscale(140) }}" reversible="false">UnFocus</animation>
            <posx>0</posx>
            <posy>0</posy>
            <control type="image">
                <visible>Control.HasFocus({{ hub_id }})</visible>
                <posx>-40</posx>
                <posy>{{ vscale(-40) }}</posy>
                <width>270</width>
                <height>{{ vscale(360) }}</height>
                <texture border="42">script.plex/drop-shadow.png</texture>
            </control>
            <control type="group">
                <posx>5</posx>
                <posy>5</posy>
                {% if theme.hubs.placeholder %}
                {# opaque card under the artwork, in a plus shape: the artwork's rounded rectangle without its corners #}
                <control type="image">
                    <posx>11</posx>
                    <posy>{{ vscale(0) }}</posy>
                    <width>158</width>
                    <height>{{ vscale(270) }}</height>
                    <texture>{{ theme.hubs.placeholder }}</texture>
                </control>
                <control type="image">
                    <posx>0</posx>
                    <posy>{{ vscale(11) }}</posy>
                    <width>180</width>
                    <height>{{ vscale(248) }}</height>
                    <texture>{{ theme.hubs.placeholder }}</texture>
                </control>
                {% else %}
                <control type="image">
                    <posx>0</posx>
                    <posy>0</posy>
                    <width>180</width>
                    <height>{{ vscale(270) }}</height>
                    <texture{% if theme.hubs.masks.poster %} diffuse="{{ theme.hubs.masks.poster }}"{% endif %}>$INFO[ListItem.Property(thumb.fallback)]</texture>
                    <aspectratio{% if theme.hubs.masks.poster %} scalediffuse="false"{% endif %}>scale</aspectratio>
                    <aspectratio{% if theme.hubs.masks.poster %} scalediffuse="false"{% endif %}>scale</aspectratio>
                </control>
                {% endif %}
                <control type="image">
                    <posx>0</posx>
                    <posy>0</posy>
                    <width>180</width>
                    <height>{{ vscale(270) }}</height>
                    <texture background="true"{% if theme.hubs.masks.poster %} diffuse="{{ theme.hubs.masks.poster }}"{% endif %}>$INFO[ListItem.Thumb]</texture>
                    <aspectratio{% if theme.hubs.masks.poster %} scalediffuse="false"{% endif %}>scale</aspectratio>
                </control>
                <control type="label">
                    <scroll>false</scroll>
                    <posx>0</posx>
                    <posy>{{ vscale(280) }}</posy>
                    <width>180</width>
                    <height>{{ vscale(35) }}</height>
                    <font>font10</font>
                    <align>center</align>
                    <aligny>center</aligny>
                    <textcolor>FFFFFFFF</textcolor>
                    <label>$INFO[ListItem.Label]</label>
                </control>
            </control>
            <control type="image">
                <visible>Control.HasFocus({{ hub_id }})</visible>
                <posx>0</posx>
                <posy>0</posy>
                <width>190</width>
                <height>{{ vscale(280) }}</height>
                <texture border="{{ theme.hubs.focus_frame.border }}">{{ theme.hubs.focus_frame.texture }}</texture>
            </control>
        </control>
    </control>
</focusedlayout>
