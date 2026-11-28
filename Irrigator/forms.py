from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, ValidationError,IntegerField,BooleanField
from wtforms.validators import DataRequired, Length, EqualTo,InputRequired,NumberRange,Optional,Regexp
from Irrigator.db import users, User


class SignInForm(FlaskForm):
    username = StringField('User name', validators=[DataRequired(), Length(min=3, max=30)])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Submit')


class SignUpForm(FlaskForm):
    username = StringField('User name', validators=[DataRequired(), Length(min=3, max=30)])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    confirm = PasswordField('Confirm password', validators=[DataRequired(), EqualTo('password', message='Passwords must match')])
    submit = SubmitField('Sign up')

    def validate_username(self, field):
        if users.search(User.username == field.data):
            raise ValidationError('That user name is already taken')


class ProfileForm(FlaskForm):
    profile_name = StringField('Profile name', validators=[InputRequired(), Length(max=30)])
    water_qty_ml = IntegerField('Water per watering (ml)', validators=[InputRequired(), NumberRange(0, 1000)])
    pump_cap_ml_hr = IntegerField('Pump capacity (ml/hr)', validators=[InputRequired(), NumberRange(1, 1000)])
    weather_based = BooleanField('Weather based')
    man_pump_on_time = IntegerField('Manual pump time (s)', validators=[InputRequired(), NumberRange(0, 99)])
    low_tank_alarm = BooleanField('Low tank alarm')
    email_alert = BooleanField('Email alert')
    monthly_report = BooleanField('Monthly report')
    percentage_excess_when_hot = IntegerField('Extra water when hot (%)', validators=[InputRequired(), NumberRange(0, 99)])
    temperature_adjust = BooleanField('Temperature adjust')
    wifi_username = StringField('WiFi name', validators=[Length(max=32)])
    wifi_password = PasswordField('WiFi password (blank = keep current)', validators=[Length(max=63)])
    email_id = StringField('Email', validators=[Optional(), Regexp(r'^[^@\s]+@[^@\s]+\.[^@\s]+$', message='Enter a valid email')])
    alert_sms_number = StringField('Alert SMS number', validators=[Optional(), Regexp(r'^\+?\d{10,15}$', message='10 to 15 digits')])
    submit = SubmitField('Save Profile')
    send = SubmitField('Save & Send to ESP32')
