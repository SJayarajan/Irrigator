from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, ValidationError,IntegerField,BooleanField
from wtforms.validators import DataRequired, Length, EqualTo,InputRequired,NumberRange,Optional,Regexp
from Irrigator.db import users, User

#CLASS DEFINITION OF SIGN IN FORM
class SignInForm(FlaskForm):
    username = StringField('User name', validators=[DataRequired(), Length(min=3, max=30)])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Submit')

#CLASS DEFINTION OF SIGNUP FORM
class SignUpForm(FlaskForm):
    username = StringField('User name', validators=[DataRequired(), Length(min=3, max=30)])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    confirm = PasswordField('Confirm password', validators=[DataRequired(), EqualTo('password', message='Passwords must match')])
    submit = SubmitField('Sign up')

    def validate_username(self, field):
        if users.search(User.username == field.data):
            raise ValidationError('That user name is already taken')

#PROFILE FORM DEFINTION
class ProfileForm(FlaskForm):
    profile_name = StringField('Profile name', validators=[InputRequired(), Length(max=30)])
    water_qty_ml = IntegerField('Water per Watering (ml)', validators=[InputRequired(), NumberRange(0, 1000)])
    pump_cap_ml_hr = IntegerField('Pump Capacity (ml/hr)', validators=[InputRequired(), NumberRange(1, 5000)])
    weather_based = BooleanField('I want the App to be Weather Based ')
    man_pump_on_time = IntegerField('Manual Pump Time (Secs)', validators=[InputRequired(), NumberRange(0, 99)])
    low_tank_alarm = BooleanField('Want Low Tank Alarm ?')
    email_alert = BooleanField('Want Email Alert ?')
    monthly_report = BooleanField('Want a Monthly Report ?')
    percentage_excess_when_hot = IntegerField('% Extra Water when Hot ', validators=[InputRequired(), NumberRange(0, 99)])
    temperature_adjust = BooleanField('Want Temperature Adjust ?')
    wifi_username = StringField('WiFi Username', validators=[Length(max=32)])
    wifi_password = PasswordField('WiFi Password (Keep blank when need Current)', validators=[Length(max=63)])
    email_id = StringField('Email Address', validators=[Optional(), Regexp(r'^[^@\s]+@[^@\s]+\.[^@\s]+$', message='Enter a valid email')])
    telegram_alert = BooleanField('Want Telegram Alert ?')
    telegram_bot_token = PasswordField('Telegram Bot Token (Blank will keep Current)', validators=[Length(max=100)])
    telegram_chat_id = StringField('Telegram chat ID',
                                        validators=[Optional(), Regexp(r'^-?\d{5,20}$', message='Digits only')])
    smtp_server = StringField('SMTP Server Name', validators=[Length(max=60)])
    smtp_port = IntegerField('SMTP Port', validators=[InputRequired(), NumberRange(1, 65535)])
    sender_email = StringField("Sender's Email", validators=[Optional(), Regexp(r'^[^@\s]+@[^@\s]+\.[^@\s]+$',
                                                                                   message='Enter a valid email')])
    sender_app_password = PasswordField('Sender App Password (If Blank means keep Current)', validators=[Length(max=64)])
    submit = SubmitField('Save Profile')
    send = SubmitField('Save & Send to ESP32')
