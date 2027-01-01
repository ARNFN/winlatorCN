package com.winlator.widget;

import android.content.Context;
import android.text.InputType;
import android.view.KeyEvent;
import android.view.View;
import android.view.inputmethod.CompletionInfo;
import android.view.inputmethod.CorrectionInfo;
import android.view.inputmethod.EditorInfo;
import android.view.inputmethod.InputConnection;
import android.view.inputmethod.InputConnectionWrapper;
import android.widget.EditText;

import com.winlator.xserver.XKeycode;
import com.winlator.xserver.XServer;

public class ImeInputView extends EditText {
    private final XServer xServer;

    public ImeInputView(Context context, XServer xServer) {
        super(context);
        this.xServer = xServer;

        setBackgroundColor(0x00000000);
        setTextColor(0x00000000);
        setHighlightColor(0x00000000);
        setCursorVisible(false);
        setFocusable(true);
        setFocusableInTouchMode(true);
        setSingleLine(false);
        setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_MULTI_LINE);
        setImeOptions(EditorInfo.IME_FLAG_NO_FULLSCREEN | EditorInfo.IME_FLAG_NO_EXTRACT_UI);
        setPadding(0, 0, 0, 0);
        setSoundEffectsEnabled(false);
        setHapticFeedbackEnabled(false);
    }

    @Override
    public InputConnection onCreateInputConnection(EditorInfo outAttrs) {
        outAttrs.inputType = InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_MULTI_LINE;
        outAttrs.imeOptions = EditorInfo.IME_FLAG_NO_FULLSCREEN | EditorInfo.IME_FLAG_NO_EXTRACT_UI;
        InputConnection base = super.onCreateInputConnection(outAttrs);
        return new ImeInputConnection(base, xServer);
    }

    private static class ImeInputConnection extends InputConnectionWrapper {
        private final XServer xServer;
        private final StringBuilder composing = new StringBuilder();

        ImeInputConnection(InputConnection target, XServer xServer) {
            super(target, true);
            this.xServer = xServer;
        }

        @Override
        public boolean commitText(CharSequence text, int newCursorPosition) {
            composing.setLength(0);
            if (text != null && text.length() > 0) xServer.keyboard.sendText(text.toString());
            return true;
        }

        @Override
        public boolean setComposingText(CharSequence text, int newCursorPosition) {
            composing.setLength(0);
            if (text != null) composing.append(text);
            return true;
        }

        @Override
        public boolean setComposingRegion(int start, int end) {
            return true;
        }

        @Override
        public boolean finishComposingText() {
            composing.setLength(0);
            return true;
        }

        @Override
        public boolean deleteSurroundingText(int beforeLength, int afterLength) {
            if (composing.length() > 0) {
                composing.setLength(0);
                return true;
            }
            for (int i = 0; i < beforeLength; i++) xServer.keyboard.sendKey(XKeycode.KEY_BKSP);
            return true;
        }

        @Override
        public boolean deleteSurroundingTextInCodePoints(int beforeLength, int afterLength) {
            return deleteSurroundingText(beforeLength, afterLength);
        }

        @Override
        public boolean sendKeyEvent(KeyEvent event) {
            xServer.keyboard.onKeyEvent(event);
            return true;
        }

        @Override
        public boolean performEditorAction(int actionCode) {
            xServer.keyboard.sendKey(XKeycode.KEY_ENTER);
            return true;
        }

        @Override
        public boolean setSelection(int start, int end) {
            return true;
        }

        @Override
        public boolean commitCompletion(CompletionInfo text) {
            return true;
        }

        @Override
        public boolean commitCorrection(CorrectionInfo correctionInfo) {
            return true;
        }
    }
}
