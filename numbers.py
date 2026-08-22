import inflect
import re
import calendar

_inflect = inflect.engine()
_comma_number_re = re.compile(r'([0-9][0-9\,]+[0-9])')
_decimal_number_re = re.compile(r'([0-9]+)\.([0-9]+)')
_pounds_re = re.compile(r'(?:£|ps)([0-9\,]*[0-9]+)')
_dollars_re = re.compile(r'\$([0-9\.\,]*[0-9]+)')
_ordinal_re = re.compile(r'[0-9]+(st|nd|rd|th)')
_number_re = re.compile(r'[0-9]+')
_special_digits_re = re.compile(r'(?i)(card ending in|call|zip code is)\s+([0-9\-]+)')
_date_re = re.compile(r'([0-9]{1,2})/([0-9]{1,2})/([0-9]{4})')
_time_re = re.compile(r'([0-9]{1,2}):([0-9]{2})(?:\s*(am|pm|a\s*m|p\s*m))?', re.IGNORECASE)


def _remove_commas(m):
  return m.group(1).replace(',', '')


def _expand_special_digits(m):
  prefix = m.group(1)
  number = m.group(2)
  digit_words = []
  for char in number:
    if char.isdigit():
      digit_words.append(_inflect.number_to_words(char))
  return f"{prefix} {' '.join(digit_words)}"


def _expand_date(m):
  month = int(m.group(1))
  day = int(m.group(2))
  year = int(m.group(3))
  if 1 <= month <= 12:
    month_name = calendar.month_name[month].lower()
  else:
    month_name = _inflect.number_to_words(month)
  day_ord = _inflect.ordinal(_inflect.number_to_words(day))
  year_word = _expand_number(re.match(r'.*', str(year)))
  return f"{month_name} {day_ord} {year_word}"


def _expand_time(m):
  hour = int(m.group(1))
  minute = int(m.group(2))
  ampm = m.group(3)
  
  hour_word = _inflect.number_to_words(hour)
  if minute == 0:
    minute_word = ""
  elif minute < 10:
    minute_word = f" oh {_inflect.number_to_words(minute)}"
  else:
    minute_word = f" {_inflect.number_to_words(minute)}"
      
  res = f"{hour_word}{minute_word}"
  if ampm:
    ampm_clean = ampm.lower().replace(' ', '').replace('.', '')
    ampm_word = " a m" if ampm_clean == "am" else " p m"
    res += ampm_word
  return res


def _expand_decimal_point(m):
  integer_part = m.group(1)
  decimal_part = m.group(2)
  decimal_words = " ".join([_inflect.number_to_words(d) for d in decimal_part])
  return f"{integer_part} point {decimal_words}"


def _expand_dollars(m):
  match = m.group(1)
  parts = match.split('.')
  if len(parts) > 2:
    return match + ' dollars'  # Unexpected format
  dollars = int(parts[0].replace(',', '')) if parts[0] else 0
  cents = int(parts[1]) if len(parts) > 1 and parts[1] else 0
  if dollars and cents:
    dollar_unit = 'dollar' if dollars == 1 else 'dollars'
    cent_unit = 'cent' if cents == 1 else 'cents'
    return '%s %s, %s %s' % (dollars, dollar_unit, cents, cent_unit)
  elif dollars:
    dollar_unit = 'dollar' if dollars == 1 else 'dollars'
    return '%s %s' % (dollars, dollar_unit)
  elif cents:
    cent_unit = 'cent' if cents == 1 else 'cents'
    return '%s %s' % (cents, cent_unit)
  else:
    return 'zero dollars'


def _expand_ordinal(m):
  return _inflect.number_to_words(m.group(0))


def _expand_number(m):
  num = int(m.group(0))
  if num > 1000 and num < 3000:
    if num == 2000:
      return 'two thousand'
    elif num > 2000 and num < 2010:
      return 'two thousand ' + _inflect.number_to_words(num % 100)
    elif num % 100 == 0:
      return _inflect.number_to_words(num // 100) + ' hundred'
    else:
      return _inflect.number_to_words(num, andword='', zero='oh', group=2).replace(', ', ' ')
  else:
    return _inflect.number_to_words(num, andword='')


def normalize_numbers(text):
  text = re.sub(_date_re, _expand_date, text)
  text = re.sub(_time_re, _expand_time, text)
  text = re.sub(_special_digits_re, _expand_special_digits, text)
  text = re.sub(_comma_number_re, _remove_commas, text)
  text = re.sub(_pounds_re, r'\1 pounds', text)
  text = re.sub(_dollars_re, _expand_dollars, text)
  text = re.sub(_decimal_number_re, _expand_decimal_point, text)
  text = re.sub(_ordinal_re, _expand_ordinal, text)
  text = re.sub(_number_re, _expand_number, text)
  return text
