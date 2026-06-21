from sklearn.base import BaseEstimator, TransformerMixin

class FeatureEngineering(BaseEstimator, TransformerMixin):

    def fit(self, X, y=None):
        return self

    def transform(self, X):

        X = X.copy()

        X["Promo_day_of_week"] = (
            X["Promo"] * X["DayOfWeek"]
        )

        X["Promo_Open"] = (
            X["Promo"] * X["Open"]
        )

        X["Weekend"] = (
            X["DayOfWeek"].isin([6, 7])
        ).astype(int)

        X["Promo_Weekend"] = (
            X["Promo"] * X["Weekend"]
        )

        return X