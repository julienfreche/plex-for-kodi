<control type="group">
    <visible>String.IsEmpty(Window.Property(use_solid_background))</visible>
    <control type="image">
        <visible>String.IsEmpty(Window.Property(use_bg_fallback)){% if not theme.background.black_base %} + String.IsEmpty(Window.Property(dynamic_backgrounds)){% endif %}</visible>
        <posx>0</posx>
        <posy>0</posy>
        <width>1920</width>
        <height>1080</height>
        <texture background="true">script.plex/home/background-fallback_black.png</texture>
    </control>
    <control type="image">
        <visible>!String.IsEmpty(Window.Property(use_bg_fallback))</visible>
        <posx>0</posx>
        <posy>0</posy>
        <width>1920</width>
        <height>1080</height>
        <texture background="true"{% if theme.background.diffuse %} diffuse="{{ theme.background.diffuse }}"{% endif %}>{{ theme.background.fallback }}</texture>
        {% include "includes/scale_background.xml.tpl" %}
    </control>
    <control type="image">
        <visible>!String.IsEmpty(Window.Property(dynamic_backgrounds))</visible>
        <posx>0</posx>
        <posy>0</posy>
        <width>1920</width>
        <height>1080</height>
        <texture background="true"{% if theme.background.diffuse %} diffuse="{{ theme.background.diffuse }}"{% endif %} fallback="script.plex/home/background-fallback_black.png">$INFO[Window.Property(background_static)]</texture>
        {% include "includes/scale_background.xml.tpl" %}
    </control>
    <control type="image">
        <visible>!String.IsEmpty(Window.Property(dynamic_backgrounds))</visible>
        <posx>0</posx>
        <posy>0</posy>
        <width>1920</width>
        <height>1080</height>
        <fadetime>1000</fadetime>
        <texture background="true"{% if theme.background.diffuse %} diffuse="{{ theme.background.diffuse }}"{% endif %}>{{ background_source|default("$INFO[Window.Property(background)]") }}</texture>
        {% include "includes/scale_background.xml.tpl" %}
    </control>
</control>