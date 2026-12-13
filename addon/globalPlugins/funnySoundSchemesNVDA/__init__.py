# -*- coding: UTF-8 -*-
# Funny Sound Schemes NVDA - global plugin
# Copyright (C) 2026 Muhammed Musthafa RV Edappal
# This file is covered by the GNU General Public License version 2.
# See the file COPYING.txt for more details.
#
# Plays a comedy .wav cue for the type of control that receives the keyboard focus
# (Tab, arrow keys, Alt+Tab, ...) or that the navigator object moves to (NVDA object navigation).
# No typing sounds and no settings panel: it works as soon as NVDA restarts after installation.

import os
import time

import addonHandler
import api
import controlTypes
import globalPluginHandler
import nvwave
from logHandler import log

from .rolemap import DEFAULT_SOUND, ROLE_SOUNDS, allSoundNames

addonHandler.initTranslation()

_SOUNDS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sounds")
# Ignore a repeat of the same object within this many seconds (duplicate focus events).
_REPEAT_SECONDS = 0.35


def _objectKey(obj):
	try:
		return (getattr(obj, "windowHandle", None), obj.role, obj.name, getattr(obj, "IA2UniqueID", None))
	except Exception:
		return id(obj)


class GlobalPlugin(globalPluginHandler.GlobalPlugin):
	def __init__(self, *args, **kwargs):
		super().__init__(*args, **kwargs)
		self._paths = {}
		for name in allSoundNames():
			path = os.path.join(_SOUNDS_DIR, name + ".wav")
			if os.path.isfile(path):
				self._paths[name] = path
		self._roleSounds = {}
		for roleName, soundName in ROLE_SOUNDS.items():
			role = getattr(controlTypes.Role, roleName, None)
			if role is not None:
				self._roleSounds[role] = soundName
		self._lastKey = None
		self._lastTime = 0.0
		self._patchNavigator()

	def terminate(self):
		self._unpatchNavigator()
		super().terminate()

	def _soundFor(self, obj):
		try:
			role = obj.role
		except Exception:
			return None
		return self._paths.get(self._roleSounds.get(role, DEFAULT_SOUND))

	def _play(self, obj):
		if obj is None:
			return
		key = _objectKey(obj)
		now = time.monotonic()
		if key == self._lastKey and now - self._lastTime < _REPEAT_SECONDS:
			return
		self._lastKey = key
		self._lastTime = now
		path = self._soundFor(obj)
		if path:
			try:
				nvwave.playWaveFile(path)
			except Exception:
				log.debugWarning("Funny Sound Schemes NVDA: could not play %s" % path, exc_info=True)

	# Keyboard focus moves.
	def event_gainFocus(self, obj, nextHandler):
		try:
			self._play(obj)
		except Exception:
			log.debugWarning("Funny Sound Schemes NVDA: focus sound failed", exc_info=True)
		nextHandler()

	# Object navigation (NVDA+numpad / NVDA+shift+arrows, review commands, ...).
	def _patchNavigator(self):
		self._originalSetNavigatorObject = api.setNavigatorObject
		original = self._originalSetNavigatorObject
		plugin = self

		def setNavigatorObject(obj, isFocus=False, *args, **kwargs):
			result = original(obj, isFocus, *args, **kwargs)
			if not isFocus:
				try:
					plugin._play(obj)
				except Exception:
					log.debugWarning("Funny Sound Schemes NVDA: navigator sound failed", exc_info=True)
			return result

		setNavigatorObject._funnySoundSchemesOriginal = original
		api.setNavigatorObject = setNavigatorObject

	def _unpatchNavigator(self):
		original = getattr(self, "_originalSetNavigatorObject", None)
		if original is not None and getattr(api.setNavigatorObject, "_funnySoundSchemesOriginal", None) is original:
			api.setNavigatorObject = original
		self._originalSetNavigatorObject = None
