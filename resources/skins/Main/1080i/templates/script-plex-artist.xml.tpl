{% extends "default.xml.tpl" %}
{% block headers %}<defaultcontrol>100</defaultcontrol>{% endblock %}
{% block content %}
<control type="group" id="50">
    <animation effect="slide" end="0,{{ vscale(-300) }}" time="200" tween="quadratic" easing="out" condition="!String.IsEmpty(Window.Property(on.extras))">Conditional</animation>

    <animation type="Conditional" condition="Integer.IsGreater(Window.Property(hub.focus),0) + Control.IsVisible(500)" reversible="true">
        <effect type="slide" end="0,{{ vscale(-500) }}" time="200" tween="quadratic" easing="out"/>
    </animation>

    <posx>0</posx>
    <posy>{{ vscale(135) }}</posy>
    <defaultcontrol>400</defaultcontrol>

    {% block buttons %}
        <control type="grouplist" id="300">
            <animation effect="fade" start="0" end="100" time="200" reversible="true">VisibleChange</animation>
            <defaultcontrol>301</defaultcontrol>
            <posx>{{ theme.artist.layout.buttons_x }}</posx>
            <posy>{{ vscale(theme.artist.layout.buttons_y) }}</posy>
            <width>600</width>
            <height>{{ vscale(145) }}</height>
            <onup>200</onup>
            <ondown>400</ondown>
            <itemgap>-50</itemgap>
            <orientation>horizontal</orientation>
            <align>{{ theme.artist.layout.buttons_align }}</align>
            <scrolltime tween="quadratic" easing="out">200</scrolltime>
            <usecontrolcoords>true</usecontrolcoords>

            {% with attr = theme.artist.buttons & template = "includes/themed_button.xml.tpl" & hitrect = {"w": 94, "h": 59} %}
                {% include template with name="info" & id=301 %}
                {% include template with name="play" & id=302 %}
                {% include template with name="shuffle" & id=303 %}
                {% include template with name="more" & id=304 %}
            {% endwith %}

        </control>
    {% endblock %}

    <control type="group">
        <posx>60</posx>
        <posy>0</posy>
        <width>1920</width>
        <height>{{ vscale(200) }}</height>
        <control type="image">
            <posx>{{ theme.artist.layout.art_x }}</posx>
            <posy>0</posy>
            <width>519</width>
            <height>{{ vscale(519) }}</height>
            <texture background="true" fallback="script.plex/thumb_fallbacks/music.png"{% if theme.hubs.masks.cover %} diffuse="{{ theme.hubs.masks.cover }}"{% endif %}>$INFO[Window.Property(thumb)]</texture>
            <aspectratio{% if theme.hubs.masks.cover %} scalediffuse="false"{% endif %}>scale</aspectratio>
        </control>
        <control type="label">
            <posx>{{ theme.artist.layout.info_x }}</posx>
            <posy>5</posy>
            <width>1190</width>
            <height>{{ vscale(40) }}</height>
            <font>font13</font>
            <align>left</align>
            <aligny>center</aligny>
            <textcolor>FFFFFFFF</textcolor>
            <label>$INFO[Window.Property(artist.title)]</label>
        </control>
        <control type="label">
            <posx>{{ theme.artist.layout.info_x }}</posx>
            <posy>{{ vscale(55) }}</posy>
            <width>1190</width>
            <height>{{ vscale(40) }}</height>
            <font>font13</font>
            <align>left</align>
            <aligny>center</aligny>
            <textcolor>FFDDDDDD</textcolor>
            <label>$INFO[Window.Property(artist.genre)]</label>
        </control>
        <control type="textbox">
            <posx>{{ theme.artist.layout.info_x }}</posx>
            <posy>{{ vscale(158) }}</posy>
            <width>1221</width>
            <height>{{ vscale(250) }}</height>
            <font>font13</font>
            <align>left</align>
            <textcolor>FFDDDDDD</textcolor>
            <label>$INFO[Window.Property(summary)]</label>
            <pagecontrol>152</pagecontrol>
        </control>
    </control>

    <control type="group" id="100">
        <visible>Integer.IsGreater(Container(400).NumItems,0) + String.IsEmpty(Window.Property(drawing))</visible>
        <defaultcontrol>400</defaultcontrol>
        <posx>0</posx>
        <posy>{{ vscale(585) }}</posy>
        <width>1920</width>
        <height>{{ vscale(360) }}</height>
        <control type="image">
            <posx>0</posx>
            <posy>0</posy>
            <width>1920</width>
            <height>{{ vscale(360) }}</height>
            <texture>script.plex/white-square.png</texture>
            <colordiffuse>20000000</colordiffuse>
        </control>
        <control type="list" id="400">
            <posx>0</posx>
            <posy>{{ vscale(-20) }}</posy>
            <width>1920</width>
            <height>{{ vscale(700) }}</height>
            <onup>300</onup>
            <ondown>401</ondown>
            <scrolltime>200</scrolltime>
            <orientation>horizontal</orientation>
            <preloaditems>2</preloaditems>
            <!-- ITEM LAYOUT ########################################## -->
            <itemlayout width="260">
                <control type="group">
                    <posx>60</posx>
                    <posy>{{ vscale(60) }}</posy>
                    <control type="group">
                        <posx>0</posx>
                        <posy>0</posy>
                        {% if theme.hubs.placeholder %}
                        {# opaque card under the artwork, in a plus shape: the artwork's rounded rectangle without its corners #}
                        <control type="image">
                            <posx>13</posx>
                            <posy>{{ vscale(0) }}</posy>
                            <width>189</width>
                            <height>{{ vscale(215) }}</height>
                            <texture>{{ theme.hubs.placeholder }}</texture>
                        </control>
                        <control type="image">
                            <posx>0</posx>
                            <posy>{{ vscale(13) }}</posy>
                            <width>215</width>
                            <height>{{ vscale(189) }}</height>
                            <texture>{{ theme.hubs.placeholder }}</texture>
                        </control>
                        {% else %}
                        <control type="image">
                            <posx>0</posx>
                            <posy>0</posy>
                            <width>215</width>
                            <height>{{ vscale(215) }}</height>
                            <texture{% if theme.hubs.masks.square %} diffuse="{{ theme.hubs.masks.square }}"{% endif %}>$INFO[ListItem.Property(thumb.fallback)]</texture>
                        </control>
                        {% endif %}
                        <control type="image">
                            <posx>0</posx>
                            <posy>0</posy>
                            <width>215</width>
                            <height>{{ vscale(215) }}</height>
                            <texture background="true"{% if theme.hubs.masks.square %} diffuse="{{ theme.hubs.masks.square }}"{% endif %}>$INFO[ListItem.Thumb]</texture>
                            <aspectratio{% if theme.hubs.masks.square %} scalediffuse="false"{% endif %}>scale</aspectratio>
                        </control>
                        <control type="group">
                            <posx>0</posx>
                            <posy>{{ vscale(220) }}</posy>
                            <control type="label">
                                <posx>0</posx>
                                <posy>0</posy>
                                <width>215</width>
                                <height>{{ vscale(30) }}</height>
                                <font>font10</font>
                                <align>center</align>
                                <textcolor>FFFFFFFF</textcolor>
                                <label>$INFO[ListItem.Label]</label>
                            </control>
                            <control type="label">
                                <posx>0</posx>
                                <posy>{{ vscale(30) }}</posy>
                                <width>215</width>
                                <height>{{ vscale(30) }}</height>
                                <font>font10</font>
                                <align>center</align>
                                <textcolor>FFFFFFFF</textcolor>
                                <label>$INFO[ListItem.Property(year)]</label>
                            </control>
                        </control>
                    </control>
                </control>
            </itemlayout>

            <!-- FOCUSED LAYOUT ####################################### -->
            <focusedlayout width="260">
                <control type="group">
                    <posx>60</posx>
                    <posy>{{ vscale(60) }}</posy>
                    <control type="group">
                        <animation effect="zoom" start="100" end="110" time="100" center="107.5,{{ vscale(107.5) }}" reversible="false">Focus</animation>
                        <animation effect="zoom" start="110" end="100" time="100" center="107.5,{{ vscale(107.5) }}" reversible="false">UnFocus</animation>
                        <control type="group">
                            <posx>0</posx>
                            <posy>0</posy>
                            <control type="image">
                                <visible>Control.HasFocus(400)</visible>
                                <posx>-40</posx>
                                <posy>{{ vscale(-40) }}</posy>
                                <width>295</width>
                                <height>{{ vscale(295) }}</height>
                                <texture border="40">script.plex/square-rounded-shadow.png</texture>
                            </control>
                            {% if theme.hubs.placeholder %}
                            {# opaque card under the artwork, in a plus shape: the artwork's rounded rectangle without its corners #}
                            <control type="image">
                                <posx>13</posx>
                                <posy>{{ vscale(0) }}</posy>
                                <width>189</width>
                                <height>{{ vscale(215) }}</height>
                                <texture>{{ theme.hubs.placeholder }}</texture>
                            </control>
                            <control type="image">
                                <posx>0</posx>
                                <posy>{{ vscale(13) }}</posy>
                                <width>215</width>
                                <height>{{ vscale(189) }}</height>
                                <texture>{{ theme.hubs.placeholder }}</texture>
                            </control>
                            {% else %}
                            <control type="image">
                                <posx>0</posx>
                                <posy>0</posy>
                                <width>215</width>
                                <height>{{ vscale(215) }}</height>
                                <texture{% if theme.hubs.masks.square %} diffuse="{{ theme.hubs.masks.square }}"{% endif %}>$INFO[ListItem.Property(thumb.fallback)]</texture>
                            </control>
                            {% endif %}
                            <control type="image">
                                <posx>0</posx>
                                <posy>0</posy>
                                <width>215</width>
                                <height>{{ vscale(215) }}</height>
                                <texture background="true"{% if theme.hubs.masks.square %} diffuse="{{ theme.hubs.masks.square }}"{% endif %}>$INFO[ListItem.Thumb]</texture>
                                <aspectratio{% if theme.hubs.masks.square %} scalediffuse="false"{% endif %}>scale</aspectratio>
                            </control>
                            <control type="group">
                                <posx>0</posx>
                                <posy>{{ vscale(220) }}</posy>
                                <control type="label">
                                    <scroll>false</scroll>
                                    <posx>0</posx>
                                    <posy>0</posy>
                                    <width>215</width>
                                    <height>{{ vscale(30) }}</height>
                                    <font>font10</font>
                                    <align>center</align>
                                    <textcolor>FFFFFFFF</textcolor>
                                    <label>$INFO[ListItem.Label]</label>
                                </control>
                                <control type="label">
                                    <posx>0</posx>
                                    <posy>{{ vscale(30) }}</posy>
                                    <width>215</width>
                                    <height>{{ vscale(30) }}</height>
                                    <font>font10</font>
                                    <align>center</align>
                                    <textcolor>FFFFFFFF</textcolor>
                                    <label>$INFO[ListItem.Property(year)]</label>
                                </control>
                            </control>
                        </control>
                        <control type="image">
                            <visible>Control.HasFocus(400)</visible>
                            <posx>-5</posx>
                            <posy>{{ vscale(-5) }}</posy>
                            <width>225</width>
                            <height>{{ vscale(225) }}</height>
                            <texture border="{{ theme.hubs.focus_frame.border }}">{{ theme.hubs.focus_frame.texture }}</texture>
                        </control>
                    </control>
                </control>
            </focusedlayout>
        </control>
    </control>

    <!-- similar artists -->
    <control type="group" id="500">
        <visible>Integer.IsGreater(Container(401).NumItems,0) + String.IsEmpty(Window.Property(drawing))</visible>
        <defaultcontrol>401</defaultcontrol>
        <width>1920</width>
        <height>{{ vscale(520) }}</height>
        <posx>0</posx>
        <posy>{{ vscale(945) }}</posy>
        <control type="label">
            <posx>60</posx>
            <posy>0</posy>
            <width>1000</width>
            <height>{{ vscale(80) }}</height>
            <font>font12</font>
            <align>left</align>
            <aligny>center</aligny>
            <textcolor>FFFFFFFF</textcolor>
            <label>{{ theme.labels.caps.open }}$INFO[Window.Property(related.header)]{{ theme.labels.caps.close }}</label>
        </control>
        <control type="list" id="401">
            <posx>0</posx>
            <posy>{{ vscale(16) }}</posy>
            <width>1920</width>
            <height>{{ vscale(520) }}</height>
            <onup>400</onup>
            <ondown>false</ondown>
            <onleft>noop</onleft>
            <onright>noop</onright>
            <scrolltime>200</scrolltime>
            <orientation>horizontal</orientation>
            <preloaditems>4</preloaditems>
            <!-- ITEM LAYOUT ########################################## -->
            <itemlayout width="260">
                <control type="group">
                    <posx>60</posx>
                    <posy>{{ vscale(60) }}</posy>
                    <control type="group">
                        <posx>0</posx>
                        <posy>0</posy>
                        {% if theme.hubs.placeholder %}
                        {# opaque card under the artwork, in a plus shape: the artwork's rounded rectangle without its corners #}
                        <control type="image">
                            <posx>13</posx>
                            <posy>{{ vscale(0) }}</posy>
                            <width>189</width>
                            <height>{{ vscale(215) }}</height>
                            <texture>{{ theme.hubs.placeholder }}</texture>
                        </control>
                        <control type="image">
                            <posx>0</posx>
                            <posy>{{ vscale(13) }}</posy>
                            <width>215</width>
                            <height>{{ vscale(189) }}</height>
                            <texture>{{ theme.hubs.placeholder }}</texture>
                        </control>
                        {% else %}
                        <control type="image">
                            <posx>0</posx>
                            <posy>0</posy>
                            <width>215</width>
                            <height>{{ vscale(215) }}</height>
                            <texture{% if theme.hubs.masks.square %} diffuse="{{ theme.hubs.masks.square }}"{% endif %}>$INFO[ListItem.Property(thumb.fallback)]</texture>
                        </control>
                        {% endif %}
                        <control type="image">
                            <posx>0</posx>
                            <posy>0</posy>
                            <width>215</width>
                            <height>{{ vscale(215) }}</height>
                            <texture background="true"{% if theme.hubs.masks.square %} diffuse="{{ theme.hubs.masks.square }}"{% endif %}>$INFO[ListItem.Thumb]</texture>
                            <aspectratio{% if theme.hubs.masks.square %} scalediffuse="false"{% endif %}>scale</aspectratio>
                        </control>
                        <control type="group">
                            <posx>0</posx>
                            <posy>{{ vscale(220) }}</posy>
                            <control type="label">
                                <posx>0</posx>
                                <posy>0</posy>
                                <width>215</width>
                                <height>{{ vscale(30) }}</height>
                                <font>font10</font>
                                <align>center</align>
                                <textcolor>FFFFFFFF</textcolor>
                                <label>$INFO[ListItem.Label]</label>
                            </control>
                            <control type="label">
                                <posx>0</posx>
                                <posy>{{ vscale(30) }}</posy>
                                <width>215</width>
                                <height>{{ vscale(30) }}</height>
                                <font>font10</font>
                                <align>center</align>
                                <textcolor>FFFFFFFF</textcolor>
                                <label>$INFO[ListItem.Property(year)]</label>
                            </control>
                        </control>
                        <control type="group">
                            <visible>!String.IsEmpty(ListItem.Property(is.boundary))</visible>
                            <control type="image">
                                <posx>0</posx>
                                <posy>0</posy>
                                <width>215</width>
                                <height>{{ vscale(215) }}</height>
                                <texture colordiffuse="FF404040">script.plex/white-square.png</texture>
                            </control>
                            <control type="image">
                                <visible>String.IsEmpty(ListItem.Property(is.updating)) + !String.IsEmpty(ListItem.Property(right.boundary))</visible>
                                <posx>77</posx>
                                <posy>{{ vscale(57.5) }}</posy>
                                <width>61</width>
                                <height>{{ vscale(100) }}</height>
                                <texture colordiffuse="40000000">script.plex/indicators/chevron-white.png</texture>
                            </control>
                            <control type="image">
                                <visible>String.IsEmpty(ListItem.Property(is.updating)) + !String.IsEmpty(ListItem.Property(left.boundary))</visible>
                                <posx>77</posx>
                                <posy>{{ vscale(57.5) }}</posy>
                                <width>61</width>
                                <height>{{ vscale(100) }}</height>
                                <texture colordiffuse="40000000">script.plex/indicators/chevron-white-l.png</texture>
                            </control>
                            <control type="image">
                                <visible>!String.IsEmpty(ListItem.Property(is.updating))</visible>
                                <posx>43.5</posx>
                                <posy>{{ vscale(43.5) }}</posy>
                                <width>128</width>
                                <height>{{ vscale(128) }}</height>
                                <texture>script.plex/home/busy.gif</texture>
                            </control>
                        </control>
                    </control>
                </control>
            </itemlayout>

            <!-- FOCUSED LAYOUT ####################################### -->
            <focusedlayout width="260">
                <control type="group">
                    <posx>60</posx>
                    <posy>{{ vscale(60) }}</posy>
                    <control type="group">
                        <animation effect="zoom" start="100" end="110" time="100" center="107.5,{{ vscale(107.5) }}" reversible="false">Focus</animation>
                        <animation effect="zoom" start="110" end="100" time="100" center="107.5,{{ vscale(107.5) }}" reversible="false">UnFocus</animation>
                        <control type="group">
                            <posx>0</posx>
                            <posy>0</posy>
                            <control type="image">
                                <visible>Control.HasFocus(400)</visible>
                                <posx>-40</posx>
                                <posy>{{ vscale(-40) }}</posy>
                                <width>295</width>
                                <height>{{ vscale(295) }}</height>
                                <texture border="40">script.plex/square-rounded-shadow.png</texture>
                            </control>
                            {% if theme.hubs.placeholder %}
                            {# opaque card under the artwork, in a plus shape: the artwork's rounded rectangle without its corners #}
                            <control type="image">
                                <posx>13</posx>
                                <posy>{{ vscale(0) }}</posy>
                                <width>189</width>
                                <height>{{ vscale(215) }}</height>
                                <texture>{{ theme.hubs.placeholder }}</texture>
                            </control>
                            <control type="image">
                                <posx>0</posx>
                                <posy>{{ vscale(13) }}</posy>
                                <width>215</width>
                                <height>{{ vscale(189) }}</height>
                                <texture>{{ theme.hubs.placeholder }}</texture>
                            </control>
                            {% else %}
                            <control type="image">
                                <posx>0</posx>
                                <posy>0</posy>
                                <width>215</width>
                                <height>{{ vscale(215) }}</height>
                                <texture{% if theme.hubs.masks.square %} diffuse="{{ theme.hubs.masks.square }}"{% endif %}>$INFO[ListItem.Property(thumb.fallback)]</texture>
                            </control>
                            {% endif %}
                            <control type="image">
                                <posx>0</posx>
                                <posy>0</posy>
                                <width>215</width>
                                <height>{{ vscale(215) }}</height>
                                <texture background="true"{% if theme.hubs.masks.square %} diffuse="{{ theme.hubs.masks.square }}"{% endif %}>$INFO[ListItem.Thumb]</texture>
                                <aspectratio{% if theme.hubs.masks.square %} scalediffuse="false"{% endif %}>scale</aspectratio>
                            </control>
                            <control type="group">
                                <posx>0</posx>
                                <posy>{{ vscale(220) }}</posy>
                                <control type="label">
                                    <scroll>false</scroll>
                                    <posx>0</posx>
                                    <posy>0</posy>
                                    <width>215</width>
                                    <height>{{ vscale(30) }}</height>
                                    <font>font10</font>
                                    <align>center</align>
                                    <textcolor>FFFFFFFF</textcolor>
                                    <label>$INFO[ListItem.Label]</label>
                                </control>
                                <control type="label">
                                    <posx>0</posx>
                                    <posy>{{ vscale(30) }}</posy>
                                    <width>215</width>
                                    <height>{{ vscale(30) }}</height>
                                    <font>font10</font>
                                    <align>center</align>
                                    <textcolor>FFFFFFFF</textcolor>
                                    <label>$INFO[ListItem.Property(year)]</label>
                                </control>
                            </control>
                        </control>
                        <control type="image">
                            <visible>Control.HasFocus(401)</visible>
                            <posx>-5</posx>
                            <posy>{{ vscale(-5) }}</posy>
                            <width>225</width>
                            <height>{{ vscale(225) }}</height>
                            <texture border="{{ theme.hubs.focus_frame.border }}">{{ theme.hubs.focus_frame.texture }}</texture>
                        </control>
                        <control type="group">
                            <visible>!String.IsEmpty(ListItem.Property(is.boundary))</visible>
                            <control type="image">
                                <posx>0</posx>
                                <posy>0</posy>
                                <width>215</width>
                                <height>{{ vscale(215) }}</height>
                                <texture colordiffuse="FF404040">script.plex/white-square.png</texture>
                            </control>
                            <control type="image">
                                <visible>String.IsEmpty(ListItem.Property(is.updating)) + !String.IsEmpty(ListItem.Property(right.boundary))</visible>
                                <posx>77</posx>
                                <posy>{{ vscale(57.5) }}</posy>
                                <width>61</width>
                                <height>{{ vscale(100) }}</height>
                                <texture colordiffuse="40000000">script.plex/indicators/chevron-white.png</texture>
                            </control>
                            <control type="image">
                                <visible>String.IsEmpty(ListItem.Property(is.updating)) + !String.IsEmpty(ListItem.Property(left.boundary))</visible>
                                <posx>77</posx>
                                <posy>{{ vscale(57.5) }}</posy>
                                <width>61</width>
                                <height>{{ vscale(100) }}</height>
                                <texture colordiffuse="40000000">script.plex/indicators/chevron-white-l.png</texture>
                            </control>
                            <control type="image">
                                <visible>!String.IsEmpty(ListItem.Property(is.updating))</visible>
                                <posx>43.5</posx>
                                <posy>{{ vscale(43.5) }}</posy>
                                <width>128</width>
                                <height>{{ vscale(128) }}</height>
                                <texture>script.plex/home/busy.gif</texture>
                            </control>
                        </control>
                    </control>
                </control>
            </focusedlayout>
        </control>
    </control>
</control>
{% endblock content %}